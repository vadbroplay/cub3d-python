import pytest

from cub3d.camera import Camera


def test_north_camera_direction() -> None:
    """Камера смотрит на север."""
    camera = Camera.from_direction("N")

    assert camera.dir_x == 0.0
    assert camera.dir_y == -1.0


def test_center_ray_matches_camera_direction() -> None:
    """Центральный луч направлен прямо."""
    camera = Camera.from_direction("E")

    ray_x, ray_y = camera.ray_direction(0.0)

    assert ray_x == camera.dir_x
    assert ray_y == camera.dir_y


def test_camera_rejects_unknown_direction() -> None:
    """Неизвестное направление отклоняется."""
    with pytest.raises(ValueError, match="Неизвестное направление"):
        Camera.from_direction("X")


def test_left_and_right_rays_differ() -> None:
    """Левый и правый лучи направлены по-разному."""
    camera = Camera.from_direction("N")

    left_ray = camera.ray_direction(-1.0)
    right_ray = camera.ray_direction(1.0)

    assert left_ray != right_ray
    assert left_ray[0] < right_ray[0]
