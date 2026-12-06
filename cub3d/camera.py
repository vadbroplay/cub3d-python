"""Направление взгляда игрока и плоскость камеры."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Camera:
    """Камера игрока для расчёта направления лучей."""

    dir_x: float
    dir_y: float
    plane_x: float
    plane_y: float

    @classmethod
    def from_direction(cls, direction: str) -> "Camera":
        """Создаёт камеру по направлению игрока."""
        directions = {
            "N": (0.0, -1.0),
            "S": (0.0, 1.0),
            "E": (1.0, 0.0),
            "W": (-1.0, 0.0),
        }

        if direction not in directions:
            raise ValueError(f"Неизвестное направление игрока: {direction}")

        dir_x, dir_y = directions[direction]
        plane_x = -dir_y * 0.66
        plane_y = dir_x * 0.66

        return cls(dir_x, dir_y, plane_x, plane_y)

    def ray_direction(self, camera_x: float) -> tuple[float, float]:
        """Вычисляет направление луча для столбца экрана."""
        ray_dir_x = self.dir_x + self.plane_x * camera_x
        ray_dir_y = self.dir_y + self.plane_y * camera_x

        return ray_dir_x, ray_dir_y
