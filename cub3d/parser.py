from dataclasses import dataclass
from pathlib import Path

from cub3d.errors import SceneFormatError


@dataclass(frozen=True)
class TexturePaths:
    """Пути к текстурам стен."""

    north: str
    south: str
    west: str
    east: str


@dataclass(frozen=True)
class Scene:
    """Данные сцены для игры."""

    textures: TexturePaths
    door_texture: str | None
    sprite_texture: str | None
    floor_color: tuple[int, int, int]
    ceiling_color: tuple[int, int, int]
    map_rows: tuple[str, ...]
    player_x: int
    player_y: int
    player_direction: str


def _parse_color(value: str) -> tuple[int, int, int]:
    """Преобразует строку RGB в кортеж цветов."""
    parts = value.split(",")
    if len(parts) != 3:
        raise SceneFormatError(f"Некорректный цвет: {value}")

    try:
        color = tuple(int(part.strip()) for part in parts)
    except ValueError as error:
        raise SceneFormatError(f"Некорректный цвет: {value}") from error

    if any(component < 0 or component > 255 for component in color):
        raise SceneFormatError(f"Значения цвета должны быть от 0 до 255: {value}")

    return color  # type: ignore[return-value]


def _validate_map(map_rows: list[str]) -> None:
    """Проверяет, что карта замкнута стенами."""
    for y, row in enumerate(map_rows):
        for x, char in enumerate(row):
            if char not in "0NSEWD":
                continue

            for neighbor_x, neighbor_y in (
                (x - 1, y),
                (x + 1, y),
                (x, y - 1),
                (x, y + 1),
            ):
                if (
                    neighbor_y < 0
                    or neighbor_y >= len(map_rows)
                    or neighbor_x < 0
                    or neighbor_x >= len(map_rows[neighbor_y])
                    or map_rows[neighbor_y][neighbor_x] == " "
                ):
                    raise SceneFormatError(
                        "карта не замкнута: "
                        f"клетка в строке {y + 1}, колонке {x + 1} "
                        "граничит с пустотой"
                    )


def parse_scene(path: str | Path) -> Scene:
    """Читает и разбирает файл сцены .cub."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()

    textures: dict[str, str] = {}
    floor_color: tuple[int, int, int] | None = None
    ceiling_color: tuple[int, int, int] | None = None
    map_rows: list[str] = []
    map_started = False

    texture_keys = {"NO", "SO", "WE", "EA"}
    optional_texture_keys = {"DO", "SP"}

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            if map_started:
                map_rows.append("")
            continue

        if not map_started:
            parts = line.split(maxsplit=1)
            key = parts[0]

            if key in texture_keys | optional_texture_keys:
                if len(parts) != 2 or not parts[1]:
                    raise SceneFormatError(f"Не указан путь текстуры: {key}")
                if key in textures:
                    raise SceneFormatError(f"Повторное описание текстуры: {key}")
                textures[key] = parts[1]
            elif key == "F":
                if floor_color is not None or len(parts) != 2:
                    raise SceneFormatError("Некорректное описание пола")
                floor_color = _parse_color(parts[1])
            elif key == "C":
                if ceiling_color is not None or len(parts) != 2:
                    raise SceneFormatError("Некорректное описание потолка")
                ceiling_color = _parse_color(parts[1])
            elif all(char in " 01NSEW" for char in raw_line):
                map_started = True
                map_rows.append(raw_line.rstrip())
            else:
                raise SceneFormatError(f"Неизвестная инструкция: {line}")
        else:
            map_rows.append(raw_line.rstrip())

    if not texture_keys.issubset(textures):
        missing = texture_keys - set(textures)
        raise SceneFormatError(f"Не указаны текстуры: {', '.join(sorted(missing))}")

    unknown_textures = set(textures) - texture_keys - optional_texture_keys
    if unknown_textures:
        raise SceneFormatError(
            f"Неизвестные текстуры: {', '.join(sorted(unknown_textures))}"
        )

    if floor_color is None or ceiling_color is None:
        raise SceneFormatError("Необходимо указать цвета пола (F) и потолка (C)")

    while map_rows and not map_rows[-1].strip():
        map_rows.pop()

    if not map_rows:
        raise SceneFormatError("Карта отсутствует")

    player_positions: list[tuple[int, int, str]] = []

    for y, row in enumerate(map_rows):
        for x, char in enumerate(row):
            if char in "NSEW":
                player_positions.append((x, y, char))
            elif char not in " 01DX":
                raise SceneFormatError(
                    f"строка {y + 1}, колонка {x + 1}: "
                    f"недопустимый символ {char!r} в карте"
                )

    if len(player_positions) != 1:
        raise SceneFormatError("На карте должен быть ровно один игрок")

    _validate_map(map_rows)
    player_x, player_y, player_direction = player_positions[0]

    return Scene(
        textures=TexturePaths(
            north=textures["NO"],
            south=textures["SO"],
            west=textures["WE"],
            east=textures["EA"],
        ),
        door_texture=textures.get("DO"),
        sprite_texture=textures.get("SP"),
        floor_color=floor_color,
        ceiling_color=ceiling_color,
        map_rows=tuple(map_rows),
        player_x=player_x,
        player_y=player_y,
        player_direction=player_direction,
    )
