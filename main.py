import sys
from pathlib import Path

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_scene


def main() -> int:
    """Читает и проверяет файл сцены."""
    if len(sys.argv) != 2:
        print("Использование: python main.py <файл.cub>", file=sys.stderr)
        return 2

    scene_path = Path(sys.argv[1])

    try:
        scene = parse_scene(scene_path)
    except SceneFormatError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("Текстуры:", scene.textures)
    print("Пол:", scene.floor_color)
    print("Потолок:", scene.ceiling_color)
    print("Карта:")
    for row in scene.map_rows:
        print(row)
    print("Игрок:", scene.player_x, scene.player_y, scene.player_direction)

    return 0


if __name__ == "__main__":
    sys.exit(main())
