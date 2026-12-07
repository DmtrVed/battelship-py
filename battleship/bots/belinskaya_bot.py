from ..map import Map, Point
from ..player import Bot, CellState, PlayerView
from ..ship import SHIP_LENGTHS


class Belinskaya_Bot(Bot):
    def place_ships(self, board: Map) -> list[list[Point]]:
        while True:
            ships: list[list[Point]] = []
            blocked: set[Point] = set()
            failed = False

            for idx, length in enumerate(sorted(SHIP_LENGTHS, reverse=True)):
                cells = self._place_ship_deceptive(board, length, blocked, idx)
                if cells is None:
                    failed = True
                    break
                ships.append(cells)
                for cell in cells:
                    blocked.add(cell)
                    blocked.update(board.neighbours(cell))

            if not failed:
                return ships

    def _place_ship_deceptive(
        self, board: Map, length: int, blocked: set[Point], ship_idx: int
    ) -> list[Point] | None:
        candidates: list[tuple[float, list[Point]]] = []
        w, h = board.width, board.height
        cx, cy = (w - 1) / 2.0, (h - 1) / 2.0

        for horizontal in (True, False):
            max_x = w - length + 1 if horizontal else w
            max_y = h if horizontal else h - length + 1

            for x in range(max_x):
                for y in range(max_y):
                    cells = [
                        board.point(x + i, y) if horizontal else board.point(x, y + i)
                        for i in range(length)
                    ]
                    valid = [c for c in cells if c is not None]
                    if len(valid) != length or any(c in blocked for c in valid):
                        continue

                    edge_count = sum(
                        1 for c in valid if c.x in (0, w - 1) or c.y in (0, h - 1)
                    )
                    dist_from_center = sum(
                        abs(c.x - cx) + abs(c.y - cy) for c in valid
                    ) / length

                    if length >= 3:
                        weight = 1.0 + (edge_count ** 2) * 6.0 + dist_from_center * 1.5
                    elif length == 2:
                        weight = 1.0 + edge_count * 4.0 + dist_from_center
                    else:
                        adj_blocked = sum(
                            1
                            for nb in board.neighbours(valid[0])
                            if nb in blocked
                        )
                        weight = 1.0 + edge_count * 2.5 + adj_blocked * 1.5

                    candidates.append((weight, valid))

        if not candidates:
            return None

        weights = [weight for weight, _ in candidates]
        chosen = self.rng.choices(candidates, weights=weights, k=1)[0]
        return chosen[1]

    def choose_shot(self, view: PlayerView) -> Point:
        board = view.board
        forbidden: set[Point] = set()
        hits: list[Point] = []

        for p in board.points():
            st = view.state(p)
            if st is CellState.MISS:
                forbidden.add(p)
            elif st is CellState.SUNK:
                forbidden.add(p)
                forbidden.update(board.neighbours(p))
            elif st is CellState.HIT:
                hits.append(p)

        hit_set = set(hits)

        for h in hits:
            for nb in board.neighbours(h):
                if nb.x != h.x and nb.y != h.y:
                    forbidden.add(nb)

        components = self._find_hit_components(board, hit_set)

        for comp in components:
            if len(comp) >= 2:
                xs = {p.x for p in comp}
                ys = {p.y for p in comp}
                if len(ys) == 1:
                    y = next(iter(ys))
                    for p in comp:
                        for dy in (-1, 1):
                            nb = board.point(p.x, y + dy)
                            if nb is not None:
                                forbidden.add(nb)
                elif len(xs) == 1:
                    x = next(iter(xs))
                    for p in comp:
                        for dx in (-1, 1):
                            nb = board.point(x + dx, p.y)
                            if nb is not None:
                                forbidden.add(nb)

        unknown_valid = [p for p in view.unknown_points() if p not in forbidden]
        if not unknown_valid:
            return self.rng.choice(view.unknown_points())

        if components:
            target_scores: dict[Point, int] = {p: 0 for p in unknown_valid}
            remaining_multi = [l for l in view.remaining_ships if l >= 2]

            for comp in components:
                comp_len = len(comp)
                for length in remaining_multi:
                    if length < comp_len:
                        continue
                    for horizontal in (True, False):
                        max_x = board.width - length + 1 if horizontal else board.width
                        max_y = board.height if horizontal else board.height - length + 1
                        for x in range(max_x):
                            for y in range(max_y):
                                cells = [
                                    board.point(x + i, y)
                                    if horizontal
                                    else board.point(x, y + i)
                                    for i in range(length)
                                ]
                                valid = [c for c in cells if c is not None]
                                if len(valid) != length:
                                    continue
                                if any(c in forbidden for c in valid):
                                    continue
                                if not comp.issubset(valid):
                                    continue
                                other_hits = hit_set - comp
                                if any(c in other_hits for c in valid):
                                    continue
                                valid_set = set(valid)
                                touches_other = False
                                for c in valid:
                                    for nb in board.neighbours(c):
                                        if nb in other_hits and nb not in valid_set:
                                            touches_other = True
                                            break
                                    if touches_other:
                                        break
                                if touches_other:
                                    continue

                                for c in valid:
                                    if c in target_scores:
                                        target_scores[c] += 1

            best_target_score = max(target_scores.values())
            if best_target_score > 0:
                best_targets = [
                    p for p, s in target_scores.items() if s == best_target_score
                ]
                return self.rng.choice(best_targets)

        scores: dict[Point, float] = {p: 0.0 for p in unknown_valid}

        for length in view.remaining_ships:
            orientations = (True,) if length == 1 else (True, False)
            weight_per_ship = float(length)
            for horizontal in orientations:
                max_x = board.width - length + 1 if horizontal else board.width
                max_y = board.height if horizontal else board.height - length + 1
                for x in range(max_x):
                    for y in range(max_y):
                        cells = [
                            board.point(x + i, y) if horizontal else board.point(x, y + i)
                            for i in range(length)
                        ]
                        valid = [c for c in cells if c is not None]
                        if len(valid) != length or any(c in forbidden for c in valid):
                            continue
                        for c in valid:
                            if c in scores:
                                scores[c] += weight_per_ship

        rem_sorted = sorted(view.remaining_ships, reverse=True)
        if len(rem_sorted) > 1:
            samples = 180
            for _ in range(samples):
                sim_blocked = set(forbidden)
                placed_all: list[Point] = []
                ok = True
                for length in rem_sorted:
                    placed = self._sample_one_ship(board, length, sim_blocked)
                    if placed is None:
                        ok = False
                        break
                    placed_all.extend(placed)
                    for c in placed:
                        sim_blocked.add(c)
                        sim_blocked.update(board.neighbours(c))
                if ok:
                    for c in placed_all:
                        if c in scores:
                            scores[c] += 2.5

        max_score = max(scores.values())
        best_points = [p for p, s in scores.items() if s == max_score]
        return self.rng.choice(best_points)

    def _find_hit_components(
        self, board: Map, hit_set: set[Point]
    ) -> list[set[Point]]:
        visited: set[Point] = set()
        components: list[set[Point]] = []
        for h in hit_set:
            if h in visited:
                continue
            comp: set[Point] = set()
            stack = [h]
            while stack:
                curr = stack.pop()
                if curr in visited:
                    continue
                visited.add(curr)
                comp.add(curr)
                for nb in board.neighbours(curr):
                    if nb in hit_set and nb not in visited and (
                        nb.x == curr.x or nb.y == curr.y
                    ):
                        stack.append(nb)
            components.append(comp)
        return components

    def _sample_one_ship(
            self, board: Map, length: int, blocked: set[Point]
    ) -> list[Point] | None:
        for _ in range(35):
            horizontal = self.rng.randrange(2) == 0
            if horizontal:
                if board.width < length:
                    continue
                x = self.rng.randrange(board.width - length + 1)
                y = self.rng.randrange(board.height)
                cells = [board.point(x + i, y) for i in range(length)]
            else:
                if board.height < length:
                    continue
                x = self.rng.randrange(board.width)
                y = self.rng.randrange(board.height - length + 1)
                cells = [board.point(x, y + i) for i in range(length)]

            valid = [c for c in cells if c is not None]
            if len(valid) == length and all(c not in blocked for c in valid):
                return valid
        return None
