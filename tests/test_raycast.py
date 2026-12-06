import pytest

from cub3d.raycast import cast_ray

MAP_ROWS = (
    "11111",
    "10001",
    "10001",
    "10001",
    "11111",
)


def test_cast_ray_hits_east_wall() -> None:
    """Луч на восток находит стену справа."""
    hit = cast_ray(
        map_rows=MAP_ROWS,
        pos_x=2.5,
        pos_y=2.5,
        ray_dir_x=1.0,
        ray_dir_y=0.0,
    )

    assert hit.map_x == 4
    assert hit.map_y == 2
    assert hit.side == 0
    assert hit.distance == pytest.approx(1.5)


def test_cast_ray_hits_north_wall() -> None:
    """Луч на север находит стену сверху."""
    hit = cast_ray(
        map_rows=MAP_ROWS,
        pos_x=2.5,
        pos_y=2.5,
        ray_dir_x=0.0,
        ray_dir_y=-1.0,
    )

    assert hit.map_x == 2
    assert hit.map_y == 0
    assert hit.side == 1
    assert hit.distance == pytest.approx(1.5)


def test_cast_ray_rejects_open_map() -> None:
    """Луч сообщает об ошибке при выходе за границы карты."""
    with pytest.raises(ValueError, match="границы карты"):
        cast_ray(
            map_rows=("000", "000", "000"),
            pos_x=1.5,
            pos_y=1.5,
            ray_dir_x=1.0,
            ray_dir_y=0.0,
        )


def test_ray_hit_exposes_perpendicular_distance() -> None:
    """Результат содержит перпендикулярное расстояние."""
    hit = cast_ray(
        map_rows=MAP_ROWS,
        pos_x=2.5,
        pos_y=2.5,
        ray_dir_x=1.0,
        ray_dir_y=0.0,
    )

    assert hit.perpendicular_distance == pytest.approx(1.5)


def test_ray_hit_exposes_wall_facing() -> None:
    """Результат содержит ориентацию грани стены."""
    hit = cast_ray(
        map_rows=MAP_ROWS,
        pos_x=2.5,
        pos_y=2.5,
        ray_dir_x=0.0,
        ray_dir_y=-1.0,
    )

    assert hit.wall_facing == 1
