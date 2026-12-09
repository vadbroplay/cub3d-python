"""Математическая основа raycasting."""

from dataclasses import dataclass
from math import inf


@dataclass(frozen=True)
class RayHit:
    """Результат пересечения луча со стеной."""

    distance: float
    map_x: int
    map_y: int
    side: int
    is_door: bool = False

    @property
    def perpendicular_distance(self) -> float:
        """Возвращает перпендикулярное расстояние до стены."""
        return self.distance

    @property
    def wall_facing(self) -> int:
        """Возвращает ориентацию грани стены: 0 или 1."""
        return self.side


def cast_ray(
    map_rows: tuple[str, ...],
    pos_x: float,
    pos_y: float,
    ray_dir_x: float,
    ray_dir_y: float,
    open_doors: set[tuple[int, int]] | None = None,
) -> RayHit:
    """Находит первую стену на пути луча с помощью алгоритма DDA."""
    map_x = int(pos_x)
    map_y = int(pos_y)

    delta_dist_x = inf if ray_dir_x == 0 else abs(1 / ray_dir_x)
    delta_dist_y = inf if ray_dir_y == 0 else abs(1 / ray_dir_y)

    if ray_dir_x < 0:
        step_x = -1
        side_dist_x = (pos_x - map_x) * delta_dist_x
    else:
        step_x = 1
        side_dist_x = (map_x + 1.0 - pos_x) * delta_dist_x

    if ray_dir_y < 0:
        step_y = -1
        side_dist_y = (pos_y - map_y) * delta_dist_y
    else:
        step_y = 1
        side_dist_y = (map_y + 1.0 - pos_y) * delta_dist_y

    while True:
        if side_dist_x < side_dist_y:
            side_dist_x += delta_dist_x
            map_x += step_x
            side = 0
        else:
            side_dist_y += delta_dist_y
            map_y += step_y
            side = 1

        if (
            map_y < 0
            or map_y >= len(map_rows)
            or map_x < 0
            or map_x >= len(map_rows[map_y])
        ):
            raise ValueError("Луч вышел за границы карты")

        cell = map_rows[map_y][map_x]
        is_door = cell == "D" and (map_x, map_y) not in (open_doors or set())

        if cell == "1" or is_door:
            if side == 0:
                distance = side_dist_x - delta_dist_x
            else:
                distance = side_dist_y - delta_dist_y

            return RayHit(
                distance=distance,
                map_x=map_x,
                map_y=map_y,
                side=side,
                is_door=is_door,
            )
