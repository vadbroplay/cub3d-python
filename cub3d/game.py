"""Игровое окно и отрисовка стен методом raycasting."""

import math

import pygame

from cub3d.camera import Camera
from cub3d.parser import Scene
from cub3d.raycast import cast_ray

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 600


class Game:
    """Простая сцена с отрисовкой стен без текстур."""

    def __init__(self, scene: Scene, scene_name: str = "Raycasting") -> None:
        self.scene = scene
        self.map_rows = scene.map_rows
        self.pos_x = scene.player_x + 0.5
        self.pos_y = scene.player_y + 0.5
        self.camera = Camera.from_direction(scene.player_direction)

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(f"cub3d — {scene_name}")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.textures = {
            "north": pygame.image.load(scene.textures.north).convert(),
            "south": pygame.image.load(scene.textures.south).convert(),
            "west": pygame.image.load(scene.textures.west).convert(),
            "east": pygame.image.load(scene.textures.east).convert(),
        }

        self.door_texture = None
        if scene.door_texture is not None:
            self.door_texture = pygame.image.load(scene.door_texture).convert()
        self.sprite_texture = None
        if scene.sprite_texture is not None:
            self.sprite_texture = pygame.image.load(
                scene.sprite_texture
            ).convert_alpha()
        self.shading_enabled = True
        self.minimap_enabled = False
        self.fps_enabled = False
        self.open_doors: set[tuple[int, int]] = set()
        self.sprites = [
            (x + 0.5, y + 0.5)
            for y, row in enumerate(self.map_rows)
            for x, cell in enumerate(row)
            if cell == "X"
        ]

    def run(self) -> None:
        """Запускает игровой цикл."""
        running = True
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
        pygame.mouse.get_rel()

        while running:
            delta_time = self.clock.tick(60) / 1000.0
            mouse_dx, _ = pygame.mouse.get_rel()
            mouse_sensitivity = 0.003

            if mouse_dx != 0:
                self._rotate(mouse_dx * mouse_sensitivity)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_f:
                        self.shading_enabled = not self.shading_enabled
                    elif event.key == pygame.K_m:
                        self.minimap_enabled = not self.minimap_enabled
                    elif event.key == pygame.K_e:
                        self._toggle_door()
                    elif event.key == pygame.K_r:
                        self.fps_enabled = not self.fps_enabled

            keys = pygame.key.get_pressed()
            rotation_speed = 2.0
            move_speed = 3.0

            if keys[pygame.K_LEFT]:
                self._rotate(-rotation_speed * delta_time)
            if keys[pygame.K_RIGHT]:
                self._rotate(rotation_speed * delta_time)

            move_x = 0.0
            move_y = 0.0

            forward = int(keys[pygame.K_w]) - int(keys[pygame.K_s])
            strafe = int(keys[pygame.K_d]) - int(keys[pygame.K_a])

            move_x = self.camera.dir_x * forward + self.camera.plane_x / 0.66 * strafe
            move_y = self.camera.dir_y * forward + self.camera.plane_y / 0.66 * strafe

            length = math.hypot(move_x, move_y)
            if length > 0:
                move_x = move_x / length * move_speed * delta_time
                move_y = move_y / length * move_speed * delta_time

                next_x = self.pos_x + move_x
                next_y = self.pos_y + move_y

                if self._is_walkable(next_x, self.pos_y):
                    self.pos_x = next_x

                if self._is_walkable(self.pos_x, next_y):
                    self.pos_y = next_y

            self._render()
            if self.minimap_enabled:
                self._render_minimap()

            if self.fps_enabled:
                fps_text = self.font.render(
                    f"FPS: {self.clock.get_fps():.0f}",
                    True,
                    (255, 255, 255),
                )
                self.screen.blit(
                    fps_text,
                    (WINDOW_WIDTH - fps_text.get_width() - 10, 10),
                )

            pygame.display.flip()

        pygame.quit()

    def _render(self) -> None:
        """Рисует потолок, пол и текстурированные стены."""
        self.screen.fill(self.scene.ceiling_color)

        pygame.draw.rect(
            self.screen,
            self.scene.floor_color,
            (
                0,
                WINDOW_HEIGHT // 2,
                WINDOW_WIDTH,
                WINDOW_HEIGHT // 2,
            ),
        )
        z_buffer = [float("inf")] * WINDOW_WIDTH
        for screen_x in range(WINDOW_WIDTH):
            camera_x = 2 * screen_x / WINDOW_WIDTH - 1
            ray_dir_x, ray_dir_y = self.camera.ray_direction(camera_x)

            hit = cast_ray(
                self.map_rows,
                self.pos_x,
                self.pos_y,
                ray_dir_x,
                ray_dir_y,
                self.open_doors,
            )

            distance = max(hit.perpendicular_distance, 0.001)
            z_buffer[screen_x] = distance
            brightness = 1.0 / (1.0 + 0.12 * distance)
            if hit.wall_facing == 1:
                brightness *= 0.8
            wall_height = max(1, int(WINDOW_HEIGHT / distance))

            wall_top = (WINDOW_HEIGHT - wall_height) // 2

            if hit.is_door and self.door_texture is not None:
                texture = self.door_texture
                if hit.wall_facing == 0:
                    wall_x = self.pos_y + distance * ray_dir_y
                else:
                    wall_x = self.pos_x + distance * ray_dir_x
                wall_x -= math.floor(wall_x)
            else:
                if hit.wall_facing == 0:
                    wall_x = self.pos_y + distance * ray_dir_y

                    if ray_dir_x > 0:
                        texture = self.textures["west"]
                        wall_x = 1.0 - (wall_x - math.floor(wall_x))
                    else:
                        texture = self.textures["east"]
                        wall_x -= math.floor(wall_x)
                else:
                    wall_x = self.pos_x + distance * ray_dir_x

                    if ray_dir_y > 0:
                        texture = self.textures["south"]
                        wall_x -= math.floor(wall_x)
                    else:
                        texture = self.textures["north"]
                        wall_x = 1.0 - (wall_x - math.floor(wall_x))

            texture_x = int(wall_x * texture.get_width())
            texture_x = max(0, min(texture_x, texture.get_width() - 1))

            texture_column = texture.subsurface((texture_x, 0, 1, texture.get_height()))

            scaled_column = pygame.transform.scale(
                texture_column,
                (1, wall_height),
            )
            if self.shading_enabled:
                shade = max(0, min(255, int(brightness * 255)))
                scaled_column.fill(
                    (shade, shade, shade),
                    special_flags=pygame.BLEND_RGB_MULT,
                )

            self.screen.blit(
                scaled_column,
                (screen_x, wall_top),
            )

        self._render_sprites(z_buffer)

    def _render_sprites(self, z_buffer: list[float]) -> None:
        """Рисует спрайты с учётом перспективы и стен."""
        if self.sprite_texture is None:
            return

        sprite_order = sorted(
            self.sprites,
            key=lambda sprite: (
                (sprite[0] - self.pos_x) ** 2 + (sprite[1] - self.pos_y) ** 2
            ),
            reverse=True,
        )

        texture_width = self.sprite_texture.get_width()
        texture_height = self.sprite_texture.get_height()

        for sprite_x, sprite_y in sprite_order:
            relative_x = sprite_x - self.pos_x
            relative_y = sprite_y - self.pos_y

            determinant = (
                self.camera.plane_x * self.camera.dir_y
                - self.camera.dir_x * self.camera.plane_y
            )
            if abs(determinant) < 1e-10:
                continue

            inverse_determinant = 1.0 / determinant

            transform_x = inverse_determinant * (
                self.camera.dir_y * relative_x - self.camera.dir_x * relative_y
            )
            transform_y = inverse_determinant * (
                -self.camera.plane_y * relative_x + self.camera.plane_x * relative_y
            )

            if transform_y <= 0.1:
                continue

            screen_x = int(WINDOW_WIDTH / 2 * (1 + transform_x / transform_y))
            sprite_height = max(1, abs(int(WINDOW_HEIGHT / transform_y)))
            sprite_width = max(1, int(sprite_height * texture_width / texture_height))

            sprite_start_y = (WINDOW_HEIGHT - sprite_height) // 2
            sprite_start_x = screen_x - sprite_width // 2

            draw_start_y = max(0, sprite_start_y)
            draw_end_y = min(
                WINDOW_HEIGHT,
                sprite_start_y + sprite_height,
            )
            draw_start_x = max(0, sprite_start_x)
            draw_end_x = min(
                WINDOW_WIDTH,
                sprite_start_x + sprite_width,
            )

            if draw_start_y >= draw_end_y or draw_start_x >= draw_end_x:
                continue

            scaled_sprite = pygame.transform.scale(
                self.sprite_texture,
                (sprite_width, sprite_height),
            )

            source_start_y = draw_start_y - sprite_start_y
            draw_height = draw_end_y - draw_start_y

            for stripe in range(draw_start_x, draw_end_x):
                if transform_y >= z_buffer[stripe]:
                    continue

                source_x = stripe - sprite_start_x
                texture_column = scaled_sprite.subsurface(
                    (source_x, source_start_y, 1, draw_height)
                )
                self.screen.blit(texture_column, (stripe, draw_start_y))

    def _render_minimap(self) -> None:
        """Отрисовывает мини-карту в левом верхнем углу."""
        tile_size = min(
            12,
            180
            // max(
                len(self.map_rows),
                max(len(row) for row in self.map_rows),
            ),
        )
        tile_size = max(3, tile_size)

        padding = 8
        map_width = max(len(row) for row in self.map_rows) * tile_size
        map_height = len(self.map_rows) * tile_size

        minimap = pygame.Surface(
            (map_width, map_height),
            pygame.SRCALPHA,
        )
        minimap.fill((0, 0, 0, 180))

        for y, row in enumerate(self.map_rows):
            for x, cell in enumerate(row):
                rect = (
                    x * tile_size,
                    y * tile_size,
                    tile_size - 1,
                    tile_size - 1,
                )

                if cell == "1":
                    pygame.draw.rect(minimap, (180, 180, 180), rect)
                elif cell == "D":
                    pygame.draw.rect(minimap, (180, 120, 40), rect)

        player_x = int(self.pos_x * tile_size)
        player_y = int(self.pos_y * tile_size)

        half_fov = math.radians(30)
        ray_count = 61
        direction_angle = math.atan2(
            self.camera.dir_y,
            self.camera.dir_x,
        )

        fov_points = [(player_x, player_y)]

        for i in range(ray_count):
            angle_offset = -half_fov + (2 * half_fov * i / (ray_count - 1))
            angle = direction_angle + angle_offset
            ray_dir_x = math.cos(angle)
            ray_dir_y = math.sin(angle)

            try:
                hit = cast_ray(
                    self.map_rows,
                    self.pos_x,
                    self.pos_y,
                    ray_dir_x,
                    ray_dir_y,
                )
                distance = hit.distance
            except ValueError:
                distance = 6.0

            end_x = player_x + int(ray_dir_x * distance * tile_size)
            end_y = player_y + int(ray_dir_y * distance * tile_size)
            fov_points.append((end_x, end_y))

        if len(fov_points) >= 3:
            fov_surface = pygame.Surface(
                (map_width, map_height),
                pygame.SRCALPHA,
            )
            pygame.draw.polygon(
                fov_surface,
                (255, 220, 0, 75),
                fov_points,
            )
            minimap.blit(fov_surface, (0, 0))

        pygame.draw.circle(
            minimap,
            (255, 50, 50),
            (player_x, player_y),
            max(2, tile_size // 3),
        )

        for sprite_x, sprite_y in self.sprites:
            minimap_sprite_x = int(sprite_x * tile_size)
            minimap_sprite_y = int(sprite_y * tile_size)

            pygame.draw.circle(
                minimap,
                (255, 255, 0),
                (minimap_sprite_x, minimap_sprite_y),
                max(2, tile_size // 3),
            )

        self.screen.blit(minimap, (padding, padding))

    def _rotate(self, angle: float) -> None:
        """Поворачивает направление взгляда и плоскость камеры."""
        import math

        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)

        dir_x = self.camera.dir_x * cos_angle - self.camera.dir_y * sin_angle
        dir_y = self.camera.dir_x * sin_angle + self.camera.dir_y * cos_angle

        plane_x = self.camera.plane_x * cos_angle - self.camera.plane_y * sin_angle
        plane_y = self.camera.plane_x * sin_angle + self.camera.plane_y * cos_angle

        self.camera = Camera(
            dir_x=dir_x,
            dir_y=dir_y,
            plane_x=plane_x,
            plane_y=plane_y,
        )

    def _is_walkable(self, x: float, y: float) -> bool:
        """Проверяет, можно ли переместиться в указанную позицию."""
        margin = 0.2

        check_points = (
            (x - margin, y - margin),
            (x + margin, y - margin),
            (x - margin, y + margin),
            (x + margin, y + margin),
        )

        for check_x, check_y in check_points:
            map_x = int(check_x)
            map_y = int(check_y)

            if (
                map_y < 0
                or map_y >= len(self.map_rows)
                or map_x < 0
                or map_x >= len(self.map_rows[map_y])
            ):
                return False

            cell = self.map_rows[map_y][map_x]

            if cell == "1":
                return False

            if cell == "D" and (map_x, map_y) not in self.open_doors:
                return False

        return True

    def _toggle_door(self) -> None:
        """Открывает или закрывает дверь перед игроком."""
        check_distance = 1.5
        target_x = self.pos_x + self.camera.dir_x * check_distance
        target_y = self.pos_y + self.camera.dir_y * check_distance

        map_x = int(target_x)
        map_y = int(target_y)

        if (
            map_y < 0
            or map_y >= len(self.map_rows)
            or map_x < 0
            or map_x >= len(self.map_rows[map_y])
        ):
            return

        if self.map_rows[map_y][map_x] != "D":
            return

        door_position = (map_x, map_y)

        if door_position in self.open_doors:
            if self._is_walkable(
                map_x + 0.5,
                map_y + 0.5,
            ):
                self.open_doors.remove(door_position)
        else:
            self.open_doors.add(door_position)
