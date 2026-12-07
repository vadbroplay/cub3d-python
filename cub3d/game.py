"""Игровое окно и отрисовка стен методом raycasting."""

import pygame

from cub3d.camera import Camera
from cub3d.parser import Scene
from cub3d.raycast import cast_ray

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 600


class Game:
    """Простая сцена с отрисовкой стен без текстур."""

    def __init__(self, scene: Scene) -> None:
        self.scene = scene
        self.map_rows = scene.map_rows
        self.pos_x = scene.player_x + 0.5
        self.pos_y = scene.player_y + 0.5
        self.camera = Camera.from_direction(scene.player_direction)

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("cub3d — Raycasting")
        self.clock = pygame.time.Clock()

    def run(self) -> None:
        """Запускает игровой цикл."""
        running = True

        while running:
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

            self._render()
            pygame.display.flip()

        pygame.quit()

    def _render(self) -> None:
        """Рисует потолок, пол и вертикальные полосы стен."""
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

        for screen_x in range(WINDOW_WIDTH):
            camera_x = 2 * screen_x / WINDOW_WIDTH - 1
            ray_dir_x, ray_dir_y = self.camera.ray_direction(camera_x)

            hit = cast_ray(
                self.map_rows,
                self.pos_x,
                self.pos_y,
                ray_dir_x,
                ray_dir_y,
            )

            distance = max(hit.perpendicular_distance, 0.001)
            wall_height = min(
                int(WINDOW_HEIGHT / distance),
                WINDOW_HEIGHT,
            )
            draw_start = (WINDOW_HEIGHT - wall_height) // 2

            color = (100, 100, 100) if hit.wall_facing == 0 else (170, 170, 170)

            pygame.draw.line(
                self.screen,
                color,
                (screen_x, draw_start),
                (screen_x, draw_start + wall_height),
            )
