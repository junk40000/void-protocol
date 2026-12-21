"""Анимированный космический корабль главного меню."""

import logging
import math
import random

import pygame

from src.core.settings import ASSETS_DIR
from src.ui.background import create_glow


class MenuShip:
    """Отображение исследовательского корабля HELIOS-7."""

    SCALE = 2

    ENGINE_POINTS = (
        (33, 30),
        (33, 98),
        (18, 53),
        (18, 75),
    )

    NAVIGATION_LIGHTS = (
        (58, 19),
        (58, 109),
        (144, 21),
        (144, 107),
    )

    def __init__(self):
        self.logger = logging.getLogger("void_protocol")

        self.time = 0.0
        self.position = pygame.Vector2(930, 375)

        self.rng = random.Random(7007)
        self.particles = []
        self.particle_timer = 0.0

        self.image = self._load_image()

        self.engine_glow = create_glow(
            58,
            (0, 157, 255),
            185,
        )

        self.light_glow = create_glow(
            18,
            (255, 38, 55),
            175,
        )

    def _load_image(self):
        path = ASSETS_DIR / "images" / "ships" / "helios_7.png"

        try:
            image = pygame.image.load(path).convert_alpha()

            width = image.get_width() * self.SCALE
            height = image.get_height() * self.SCALE

            self.logger.info(
                "Загружен графический ресурс HELIOS-7."
            )

            return pygame.transform.scale(
                image,
                (width, height),
            )

        except (OSError, pygame.error) as error:
            self.logger.warning(
                "E001: Не удалось загрузить корабль: %s",
                error,
            )

            return None

    def update(self, dt):
        self.time += dt

        self.position.x = (
            930 + math.sin(self.time * 0.27) * 13
        )

        self.position.y = (
            375 + math.sin(self.time * 0.65) * 8
        )

        if self.image is None:
            return

        self.particle_timer += dt

        if self.particle_timer >= 0.035:
            self.particle_timer = 0.0

            rect = self.image.get_rect(
                center=(
                    int(self.position.x),
                    int(self.position.y),
                )
            )

            for ex, ey in self.ENGINE_POINTS:
                self.particles.append([
                    rect.x + ex * self.SCALE - 22,
                    rect.y + ey * self.SCALE
                    + self.rng.uniform(-5, 5),
                    self.rng.uniform(65, 135),
                    self.rng.uniform(-7, 7),
                    self.rng.uniform(0.25, 0.65),
                ])

        for particle in self.particles:
            particle[0] -= particle[2] * dt
            particle[1] += particle[3] * dt
            particle[4] -= dt

        self.particles = [
            particle
            for particle in self.particles
            if particle[4] > 0
        ]

    def _draw_engine(self, surface, x, y, index):
        """Отрисовка энергетического двигателя."""

        phase = self.time * 17 + index * 1.9

        length = int(
            47
            + math.sin(phase) * 6
            + math.sin(phase * 1.7) * 3
        )

        surface.blit(
            self.engine_glow,
            (x - 75, y - 58),
        )

        pygame.draw.polygon(
            surface,
            (8, 67, 130),
            [
                (x, y - 8),
                (x - 18, y - 7),
                (x - length - 12, y),
                (x - 18, y + 7),
                (x, y + 8),
            ],
        )

        pygame.draw.polygon(
            surface,
            (9, 150, 224),
            [
                (x, y - 6),
                (x - 13, y - 5),
                (x - length, y),
                (x - 13, y + 5),
                (x, y + 6),
            ],
        )

        pygame.draw.polygon(
            surface,
            (86, 232, 255),
            [
                (x, y - 4),
                (x - int(length * 0.68), y),
                (x, y + 4),
            ],
        )

        pygame.draw.line(
            surface,
            (216, 252, 255),
            (x, y),
            (x - int(length * 0.37), y),
            3,
        )

    def draw(self, surface):
        if self.image is None:
            return

        rect = self.image.get_rect(
            center=(
                int(self.position.x),
                int(self.position.y),
            )
        )

        # Частицы энергетического выхлопа.
        for x, y, speed, vertical_speed, lifetime in self.particles:
            power = min(1.0, lifetime / 0.45)

            color = (
                int(25 * power),
                int(140 * power),
                int(220 * power),
            )

            pygame.draw.line(
                surface,
                color,
                (int(x), int(y)),
                (int(x + 3), int(y)),
                1,
            )

        # Пламя двигателей.
        for index, (ex, ey) in enumerate(self.ENGINE_POINTS):
            x = rect.x + ex * self.SCALE
            y = rect.y + ey * self.SCALE

            self._draw_engine(
                surface,
                x,
                y,
                index,
            )

        # Основной спрайт корабля.
        surface.blit(self.image, rect)

        # Мерцающие бортовые огни.
        for index, (lx, ly) in enumerate(
            self.NAVIGATION_LIGHTS
        ):
            phase = self.time * 3.2 + index * 0.4

            if math.sin(phase) > 0.35:
                x = rect.x + lx * self.SCALE
                y = rect.y + ly * self.SCALE

                surface.blit(
                    self.light_glow,
                    (x - 18, y - 18),
                )

                pygame.draw.circle(
                    surface,
                    (255, 86, 90),
                    (x, y),
                    2,
                )

                pygame.draw.circle(
                    surface,
                    (255, 205, 205),
                    (x, y),
                    1,
                )
