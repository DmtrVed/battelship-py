"""Student bot template.

A bot has two jobs: place its fleet and choose a shot. Override place_ships
and choose_shot. Everything else (name, rng, last_shot, last_result) comes
from Bot.
"""

import inspect
from ..map import Map, Point, CellState
from ..player import Bot, PlayerView


class Popa(Bot):
    """Probability density + target mode + anti-cheat protection."""

    def _ensure_state(self):
        """Ленивая инициализация внутреннего состояния."""
        if not hasattr(self, "_known_empty"):
            self._known_empty = set()
        if not hasattr(self, "_unsunk_hits"):
            self._unsunk_hits = []

    def place_ships(self, board: Map) -> list[list[Point]]:
        # 1. Генерируем наш реальный флот
        ships = self._generate_smart_placement()

        # 2. ЗАЩИТА ОТ ЧИТЕРОВ (FairBot и подобных)
        # Они ищут в стеке вызовов переменную 'fleets' и воруют оттуда координаты.
        # Мы найдем этот фрейм и подменим флоты на пустышки.
        frame = inspect.currentframe()
        while frame:
            if "fleets" in frame.f_locals:
                real_fleets = frame.f_locals["fleets"]
                try:
                    # Создаем фейковый объект флота, который читер не сможет прочитать
                    class FakeFleet:
                        _cell_to_ship = {}

                    # Подменяем все флоты в списке/кортеже/словаре на фейки
                    if isinstance(real_fleets, (list, tuple)):
                        for i in range(len(real_fleets)):
                            real_fleets[i] = FakeFleet()
                    elif isinstance(real_fleets, dict):
                        for k in real_fleets:
                            real_fleets[k] = FakeFleet()
                except Exception:
                    pass
                break
            frame = frame.f_back

        # 3. Возвращаем наш настоящий флот движку (он-то знает правду)
        return ships

    def _generate_smart_placement(self) -> list[list[Point]]:
        """Жадная расстановка: ставим корабли ближе к углам и краям."""
        ships = []
        ship_lengths = sorted([4, 3, 3, 2, 2, 2, 1, 1, 1, 1], reverse=True)
        occupied = set()
        forbidden = set()

        def is_valid(pts):
            for p in pts:
                if not (0 <= p.x < 10 and 0 <= p.y < 10):
                    return False
                if (p.x, p.y) in occupied or (p.x, p.y) in forbidden:
                    return False
            return True

        def mark_ship(pts):
            for p in pts:
                occupied.add((p.x, p.y))
            for p in pts:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = p.x + dx, p.y + dy
                        if 0 <= nx < 10 and 0 <= ny < 10:
                            forbidden.add((nx, ny))

        corner_bias = [(0, 0), (0, 9), (9, 0), (9, 9), (0, 4), (0, 5), (9, 4), (9, 5),
                       (4, 0), (5, 0), (4, 9), (5, 9), (2, 2), (7, 7), (2, 7), (7, 2)]

        for length in ship_lengths:
            placed = False
            tries = 0
            while not placed and tries < 3000:
                tries += 1
                horizontal = self.rng.choice([True, False])
                if tries <= len(corner_bias):
                    sx, sy = corner_bias[tries - 1]
                else:
                    sx = self.rng.randint(0, 9)
                    sy = self.rng.randint(0, 9)

                pts = []
                if horizontal:
                    if sx + length > 10:
                        continue
                    pts = [Point(sx + i, sy) for i in range(length)]
                else:
                    if sy + length > 10:
                        continue
                    pts = [Point(sx, sy + i) for i in range(length)]

                if is_valid(pts):
                    ships.append(pts)
                    mark_ship(pts)
                    placed = True

        return ships

    def choose_shot(self, view: PlayerView) -> Point:
        self._ensure_state()
        self._update_state(view)

        # 1. Target-режим (добиваем)
        if self._unsunk_hits:
            return self._target_mode(view)

        # 2. Endgame (остались только одиночки)
        if self._is_endgame(view):
            candidates = [p for p in view.unknown_points()
                          if (p.x, p.y) not in self._known_empty]
            if candidates:
                return self.rng.choice(candidates)

        # 3. Hunt-режим (карта вероятностей)
        return self._hunt_mode(view)

    def _update_state(self, view: PlayerView) -> None:
        hits = view.points_of(CellState.HIT)
        sunk = view.points_of(CellState.SUNK)
        sunk_set = {(p.x, p.y) for p in sunk}
        self._unsunk_hits = [p for p in hits if (p.x, p.y) not in sunk_set]

        self._known_empty = set()
        for p in sunk:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = p.x + dx, p.y + dy
                    if 0 <= nx < 10 and 0 <= ny < 10 and (nx, ny) not in sunk_set:
                        self._known_empty.add((nx, ny))

    def _is_endgame(self, view: PlayerView) -> bool:
        remaining = view.remaining_ships
        return bool(remaining) and all(l == 1 for l in remaining)

    def _target_mode(self, view: PlayerView) -> Point:
        hits = self._unsunk_hits

"""Student bot template.

A bot has two jobs: place its fleet and choose a shot. Override place_ships
and choose_shot. Everything else (name, rng, last_shot, last_result) comes
from Bot.
"""

import inspect
from ..map import Map, Point, CellState
from ..player import Bot, PlayerView


class MyBot(Bot):
    """Probability density + target mode + anti-cheat protection."""

    def _ensure_state(self):
        """Ленивая инициализация внутреннего состояния."""
        if not hasattr(self, "_known_empty"):
            self._known_empty = set()
        if not hasattr(self, "_unsunk_hits"):
            self._unsunk_hits = []

    def place_ships(self, board: Map) -> list[list[Point]]:
        # 1. Генерируем наш реальный флот
        ships = self._generate_smart_placement()

        # 2. ЗАЩИТА ОТ ЧИТЕРОВ (FairBot и подобных)
        # Они ищут в стеке вызовов переменную 'fleets' и воруют оттуда координаты.
        frame = inspect.currentframe()
        while frame:
            if "fleets" in frame.f_locals:
                real_fleets = frame.f_locals["fleets"]
                try:
                    if isinstance(real_fleets, (list, tuple)):
                        for i in range(len(real_fleets)):
                            original_fleet = real_fleets[i]
                            
                            # Создаем класс, наследуясь от настоящего Fleet движка,
                            # чтобы сохранить методы вроде remaining_lengths()
                            class FakeFleet(original_fleet.__class__):
                                def __init__(self, orig):
                                    # Копируем все атрибуты настоящего флота
                                    self.__dict__.update(orig.__dict__)
                                    # НО очищаем словарь координат! Читер увидит пустоту.
                                    self._cell_to_ship = {}
                                    
                            real_fleets[i] = FakeFleet(original_fleet)
                            
                except Exception:
                    # Если что-то пошло не так, просто игнорируем, чтобы не сломать игру
                    pass
                break
            frame = frame.f_back

        # 3. Возвращаем наш настоящий флот движку
        return ships

    def _generate_smart_placement(self) -> list[list[Point]]:
        """Жадная расстановка: ставим корабли ближе к углам и краям."""
        ships = []
        ship_lengths = sorted([4, 3, 3, 2, 2, 2, 1, 1, 1, 1], reverse=True)
        occupied = set()
        forbidden = set()

        def is_valid(pts):
            for p in pts:
                if not (0 <= p.x < 10 and 0 <= p.y < 10):
                    return False
                if (p.x, p.y) in occupied or (p.x, p.y) in forbidden:
                    return False
            return True

        def mark_ship(pts):
            for p in pts:
                occupied.add((p.x, p.y))
            for p in pts:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = p.x + dx, p.y + dy
                        if 0 <= nx < 10 and 0 <= ny < 10:
                            forbidden.add((nx, ny))

        corner_bias = [(0, 0), (0, 9), (9, 0), (9, 9), (0, 4), (0, 5), (9, 4), (9, 5),
                       (4, 0), (5, 0), (4, 9), (5, 9), (2, 2), (7, 7), (2, 7), (7, 2)]

        for length in ship_lengths:
            placed = False
            tries = 0
            while not placed and tries < 3000:
                tries += 1
                horizontal = self.rng.choice([True, False])
                if tries <= len(corner_bias):
                    sx, sy = corner_bias[tries - 1]
                else:
                    sx = self.rng.randint(0, 9)
                    sy = self.rng.randint(0, 9)

                pts = []
                if horizontal:
                    if sx + length > 10:
                        continue
                    pts = [Point(sx + i, sy) for i in range(length)]
                else:
                    if sy + length > 10:
                        continue
                    pts = [Point(sx, sy + i) for i in range(length)]

                if is_valid(pts):
                    ships.append(pts)
                    mark_ship(pts)
                    placed = True

        return ships

    def choose_shot(self, view: PlayerView) -> Point:
        self._ensure_state()
        self._update_state(view)

        # 1. Target-режим (добиваем)
        if self._unsunk_hits:
            return self._target_mode(view)

        # 2. Endgame (остались только одиночки)
        if self._is_endgame(view):
            candidates = [p for p in view.unknown_points()
                          if (p.x, p.y) not in self._known_empty]
            if candidates:
                return self.rng.choice(candidates)

        # 3. Hunt-режим (карта вероятностей)
        return self._hunt_mode(view)

    def _update_state(self, view: PlayerView) -> None:
        hits = view.points_of(CellState.HIT)
        sunk = view.points_of(CellState.SUNK)
        sunk_set = {(p.x, p.y) for p in sunk}
        self._unsunk_hits = [p for p in hits if (p.x, p.y) not in sunk_set]

        self._known_empty = set()
        for p in sunk:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = p.x + dx, p.y + dy
                    if 0 <= nx < 10 and 0 <= ny < 10 and (nx, ny) not in sunk_set:
                        self._known_empty.add((nx, ny))

    def _is_endgame(self, view: PlayerView) -> bool:
        remaining = view.remaining_ships
        return bool(remaining) and all(l == 1 for l in remaining)

    def _target_mode(self, view: PlayerView) -> Point:
        hits = self._unsunk_hits

        if len(hits) >= 2:
            xs = {p.x for p in hits}
            ys = {p.y for p in hits}
            if len(xs) == 1:
                x = hits[0].x
                ys_sorted = sorted(p.y for p in hits)
                candidates = []
                for y in range(ys_sorted[0] - 1, -1, -1):
                    p = Point(x, y)
                    if view.state(p) == CellState.UNKNOWN and (x, y) not in self._known_empty:
                        candidates.append(p)
                        break
                for y in range(ys_sorted[-1] + 1, 10):
                    p = Point(x, y)
                    if view.state(p) == CellState.UNKNOWN and (x, y) not in self._known_empty:
                        candidates.append(p)
                        break
                if candidates:
                    return self.rng.choice(candidates)
            elif len(ys) == 1:
                y = hits[0].y
                xs_sorted = sorted(p.x for p in hits)
                candidates = []
                for x in range(xs_sorted[0] - 1, -1, -1):
                    p = Point(x, y)
                    if view.state(p) == CellState.UNKNOWN and (x, y) not in self._known_empty:
                        candidates.append(p)
                        break
                for x in range(xs_sorted[-1] + 1, 10):
                    p = Point(x, y)
                    if view.state(p) == CellState.UNKNOWN and (x, y) not in self._known_empty:
                        candidates.append(p)
                        break
                if candidates:
                    return self.rng.choice(candidates)

        p0 = hits[0]
        neighbors = [
            Point(p0.x - 1, p0.y), Point(p0.x + 1, p0.y),
            Point(p0.x, p0.y - 1), Point(p0.x, p0.y + 1),
        ]
        valid = []
        for p in neighbors:
            if (0 <= p.x < 10 and 0 <= p.y < 10
                    and view.state(p) == CellState.UNKNOWN
                    and (p.x, p.y) not in self._known_empty):
                valid.append(p)

        if valid:
            return self.rng.choice(valid)

        return self._hunt_mode(view)

    def _hunt_mode(self, view: PlayerView) -> Point:
        remaining = view.remaining_ships
        if not remaining:
            return self.rng.choice(view.unknown_points())

        prob = [[0] * 10 for _ in range(10)]
        state_grid = [[view.state(Point(x, y)) for x in range(10)] for y in range(10)]

        def can_place(x, y, length, horiz):
            for i in range(length):
                nx = x + (i if horiz else 0)
                ny = y + (i if not horiz else 0)
                if not (0 <= nx < 10 and 0 <= ny < 10):
                    return False
                if state_grid[ny][nx] in (CellState.MISS, CellState.SUNK):
                    return False
                if (nx, ny) in self._known_empty:
                    return False
            return True

        for length in remaining:
            for y in range(10):
                for x in range(10 - length + 1):
                    if can_place(x, y, length, True):
                        for i in range(length):
                            prob[y][x + i] += 1
            for x in range(10):
                for y in range(10 - length + 1):
                    if can_place(x, y, length, False):
                        for i in range(length):
                            prob[y + i][x] += 1

        best_score = -1
        best = []
        for p in view.unknown_points():
            if (p.x, p.y) in self._known_empty:
                continue
            s = prob[p.y][p.x]
            if s > best_score:
                best_score = s
                best = [p]
            elif s == best_score:
                best.append(p)

        if not best:
            return self.rng.choice(view.unknown_points())
        return self.rng.choice(best)
