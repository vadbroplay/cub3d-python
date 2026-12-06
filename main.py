from cub3d.parser import parse_scene


def main() -> None:
    """Проверяет чтение тестовой сцены."""
    scene = parse_scene("maps/test.cub")

    print("Текстуры:", scene.textures)
    print("Пол:", scene.floor_color)
    print("Потолок:", scene.ceiling_color)
    print("Карта:")
    for row in scene.map_rows:
        print(row)
    print("Игрок:", scene.player_x, scene.player_y, scene.player_direction)


if __name__ == "__main__":
    main()
