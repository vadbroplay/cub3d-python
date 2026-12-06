"""Ошибки проекта cub3d."""


class CubError(Exception):
    """Базовая ошибка проекта."""


class SceneFormatError(CubError):
    """Ошибка формата файла сцены."""
