import pytest

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_scene

SCENE_TEXT = """\
NO ./textures/north.png
SO ./textures/south.png
WE ./textures/west.png
EA ./textures/east.png

F 220,100,0
C 225,30,0

111111
100001
10N001
100001
111111
"""


def test_parse_valid_scene(tmp_path) -> None:
    """Парсер корректно читает правильную сцену."""
    scene_file = tmp_path / "test.cub"
    scene_file.write_text(SCENE_TEXT, encoding="utf-8")

    scene = parse_scene(scene_file)

    assert scene.textures.north == "./textures/north.png"
    assert scene.textures.south == "./textures/south.png"
    assert scene.textures.west == "./textures/west.png"
    assert scene.textures.east == "./textures/east.png"
    assert scene.floor_color == (220, 100, 0)
    assert scene.ceiling_color == (225, 30, 0)
    assert len(scene.map_rows) == 5
    assert (scene.player_x, scene.player_y) == (2, 2)
    assert scene.player_direction == "N"


def test_parse_invalid_color(tmp_path) -> None:
    """Парсер отклоняет неправильный цвет."""
    scene_file = tmp_path / "bad_color.cub"
    invalid_scene = SCENE_TEXT.replace("F 220,100,0", "F 300,100,0")
    scene_file.write_text(invalid_scene, encoding="utf-8")

    with pytest.raises(SceneFormatError, match="от 0 до 255"):
        parse_scene(scene_file)


def test_parse_scene_without_player(tmp_path) -> None:
    """Парсер отклоняет карту без игрока."""
    scene_file = tmp_path / "no_player.cub"
    invalid_scene = SCENE_TEXT.replace("10N001", "100001")
    scene_file.write_text(invalid_scene, encoding="utf-8")

    with pytest.raises(SceneFormatError, match="ровно один игрок"):
        parse_scene(scene_file)


def test_parse_unclosed_map(tmp_path) -> None:
    """Парсер отклоняет незамкнутую карту."""
    scene_file = tmp_path / "unclosed_map.cub"
    invalid_scene = SCENE_TEXT.replace("111111\n", "110111\n", 1)
    scene_file.write_text(invalid_scene, encoding="utf-8")

    with pytest.raises(SceneFormatError, match="карта не замкнута"):
        parse_scene(scene_file)


def test_parse_scene_with_door_texture(tmp_path) -> None:
    """Парсер сохраняет путь к текстуре двери."""
    scene_file = tmp_path / "door.cub"
    scene_text = SCENE_TEXT.replace(
        "EA ./textures/east.png",
        "EA ./textures/east.png\nDO ./textures/door.png",
    )
    scene_file.write_text(scene_text, encoding="utf-8")

    scene = parse_scene(scene_file)

    assert scene.door_texture == "./textures/door.png"


def test_parse_scene_without_door_texture(tmp_path) -> None:
    """Старые сцены без текстуры двери продолжают работать."""
    scene_file = tmp_path / "no_door.cub"
    scene_file.write_text(SCENE_TEXT, encoding="utf-8")

    scene = parse_scene(scene_file)

    assert scene.door_texture is None


def test_parse_scene_with_door_cell(tmp_path) -> None:
    """Парсер принимает символ D в качестве двери."""
    scene_file = tmp_path / "door_cell.cub"
    scene_text = SCENE_TEXT.replace("100001", "10D001", 1)
    scene_file.write_text(scene_text, encoding="utf-8")

    scene = parse_scene(scene_file)

    assert "D" in scene.map_rows[1]
