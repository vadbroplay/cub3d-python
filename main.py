import sys
from pathlib import Path

import pygame

from cub3d.errors import SceneFormatError
from cub3d.game import Game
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

    pygame.init()
    Game(scene, scene_path.name).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
