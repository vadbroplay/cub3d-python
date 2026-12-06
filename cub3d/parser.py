from dataclasses import dataclass
from pathlib import Path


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
        raise ValueError(f"Некорректный цвет: {value}")

    try:
        color = tuple(int(part.strip()) for part in parts)
    except ValueError as error:
        raise ValueError(f"Некорректный цвет: {value}") from error

    if any(component < 0 or component > 255 for component in color):
        raise ValueError(f"Значения цвета должны быть от 0 до 255: {value}")

    return color  # type: ignore[return-value]


def parse_scene(path: str | Path) -> Scene:
    """Читает и разбирает файл сцены .cub."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()

    textures: dict[str, str] = {}
    floor_color: tuple[int, int, int] | None = None
    ceiling_color: tuple[int, int, int] | None = None
    map_rows: list[str] = []
    map_started = False

    texture_keys = {"NO", "SO", "WE", "EA"}

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            if map_started:
                map_rows.append("")
            continue

        if not map_started:
            parts = line.split(maxsplit=1)
            key = parts[0]

            if key in texture_keys:
                if len(parts) != 2 or not parts[1]:
                    raise ValueError(f"Не указан путь текстуры: {key}")
                if key in textures:
                    raise ValueError(f"Повторное описание текстуры: {key}")
                textures[key] = parts[1]
            elif key == "F":
                if floor_color is not None or len(parts) != 2:
                    raise ValueError("Некорректное описание пола")
                floor_color = _parse_color(parts[1])
            elif key == "C":
                if ceiling_color is not None or len(parts) != 2:
                    raise ValueError("Некорректное описание потолка")
                ceiling_color = _parse_color(parts[1])
            elif all(char in " 01NSEW" for char in raw_line):
                map_started = True
                map_rows.append(raw_line.rstrip())
            else:
                raise ValueError(f"Неизвестная инструкция: {line}")
        else:
            map_rows.append(raw_line.rstrip())

    if set(textures) != texture_keys:
        missing = texture_keys - set(textures)
        raise ValueError(f"Не указаны текстуры: {', '.join(sorted(missing))}")

    if floor_color is None or ceiling_color is None:
        raise ValueError("Необходимо указать цвета пола (F) и потолка (C)")

    while map_rows and not map_rows[-1].strip():
        map_rows.pop()

    if not map_rows:
        raise ValueError("Карта отсутствует")

    player_positions: list[tuple[int, int, str]] = []

    for y, row in enumerate(map_rows):
        for x, char in enumerate(row):
            if char in "NSEW":
                player_positions.append((x, y, char))
            elif char not in " 01":
                raise ValueError(f"Недопустимый символ карты: {char}")

    if len(player_positions) != 1:
        raise ValueError("На карте должен быть ровно один игрок")

    player_x, player_y, player_direction = player_positions[0]

    return Scene(
        textures=TexturePaths(
            north=textures["NO"],
            south=textures["SO"],
            west=textures["WE"],
            east=textures["EA"],
        ),
        floor_color=floor_color,
        ceiling_color=ceiling_color,
        map_rows=tuple(map_rows),
        player_x=player_x,
        player_y=player_y,
        player_direction=player_direction,
    )
