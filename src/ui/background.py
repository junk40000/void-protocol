"""Анимированный космический фон Void Protocol."""

import math
import random

import pygame

from src.core.settings import WIDTH, HEIGHT, BACKGROUND


def create_glow(radius, color, intensity=135):
    """Создаёт радиальное свечение."""

    surface = pygame.Surface(
        (radius * 2, radius * 2),
        pygame.SRCALPHA,
    )

    for r in range(radius, 0, -2):
        factor = (1 - r / radius) ** 2
        alpha = int(intensity * factor)

        pygame.draw.circle(
            surface,
            (*color, alpha),
            (radius, radius),
            r,
        )

    return surface


class SpaceBackground:
    """Космическое пространство с эффектом параллакса."""

    def __init__(self):
        self.time = 0.0
        self.rng = random.Random(7421)

        self.background = pygame.Surface((WIDTH, HEIGHT))
        self.background.fill(BACKGROUND)

        self.stars = []

        self._create_nebula()
        self._create_stars()

        self.planet = self._create_planet()

    def _create_nebula(self):
        """Генерирует цветовые слои туманностей."""

        layers = [
            (890, 290, 460, (12, 76, 132), 155),
            (1080, 500, 380, (69, 24, 119), 145),
            (690, 120, 350, (5, 62, 102), 110),
            (220, 650, 320, (8, 35, 66), 120),
            (1140, 90, 260, (23, 92, 125), 90),
        ]

        for x, y, radius, color, power in layers:
            glow = create_glow(radius, color, power)

            self.background.blit(
                glow,
                (x - radius, y - radius),
            )

        for _ in range(65):
            x = self.rng.randint(500, 1320)
            y = self.rng.randint(-50, 760)
            radius = self.rng.randint(40, 180)

            color = self.rng.choice([
                (20, 76, 120),
                (50, 25, 100),
                (10, 60, 100),
            ])

            glow = create_glow(radius, color, 25)

            self.background.blit(
                glow,
                (x - radius, y - radius),
            )

    def _create_stars(self):
        """Создаёт звёзды на разной глубине."""

        for _ in range(520):
            self.stars.append([
                self.rng.uniform(0, WIDTH),
                self.rng.uniform(0, HEIGHT),
                self.rng.uniform(0.1, 1.0),
                self.rng.uniform(0, math.tau),
            ])

    def _create_planet(self):
        """Генерирует планету с атмосферой и рельефом."""

        size = 650
        center = size // 2
        radius = 218

        result = pygame.Surface(
            (size, size),
            pygame.SRCALPHA,
        )

        atmosphere = create_glow(
            center,
            (17, 131, 210),
            230,
        )

        result.blit(atmosphere, (0, 0))

        for r in range(radius + 15, radius, -1):
            alpha = int(100 * (1 - (r - radius) / 16))

            pygame.draw.circle(
                result,
                (46, 157, 224, alpha),
                (center, center),
                r,
            )

        planet = pygame.Surface(
            (size, size),
            pygame.SRCALPHA,
        )

        pygame.draw.circle(
            planet,
            (24, 70, 100),
            (center, center),
            radius,
        )

        # Слоистая поверхность газовой планеты.
        for row in range(-radius, radius):
            width = int(
                math.sqrt(max(0, radius ** 2 - row ** 2))
            )

            wave = (
                math.sin(row * 0.055) * 11
                + math.sin(row * 0.17) * 5
                + math.sin(row * 0.012) * 9
            )

            noise = self.rng.randint(-3, 3)

            color = (
                max(0, int(28 + wave * 0.55 + noise)),
                max(0, int(75 + wave + noise)),
                max(0, int(109 + wave + noise)),
            )

            pygame.draw.line(
                planet,
                color,
                (center - width, center + row),
                (center + width, center + row),
            )

        # Отдельные атмосферные полосы.
        for _ in range(180):
            row = self.rng.randint(-195, 195)

            width = int(
                math.sqrt(radius ** 2 - row ** 2)
            )

            start = self.rng.randint(
                -width + 3,
                max(-width + 3, width - 25),
            )

            end = min(
                width - 2,
                start + self.rng.randint(20, 130),
            )

            pygame.draw.line(
                planet,
                self.rng.choice([
                    (39, 94, 125),
                    (44, 101, 130),
                    (19, 58, 88),
                    (27, 76, 107),
                ]),
                (center + start, center + row),
                (center + end, center + row),
                self.rng.randint(1, 2),
            )

        # Затемнение ночной стороны.
        shadow = pygame.Surface(
            (size, size),
            pygame.SRCALPHA,
        )

        for x in range(center - radius, center + radius + 1):
            offset = x - center
            h = int(
                math.sqrt(max(0, radius ** 2 - offset ** 2))
            )

            factor = (offset + radius) / (radius * 2)
            alpha = int(242 * factor ** 1.2)

            pygame.draw.line(
                shadow,
                (3, 7, 18, alpha),
                (x, center - h),
                (x, center + h),
            )

        planet.blit(shadow, (0, 0))

        pygame.draw.arc(
            planet,
            (94, 190, 229),
            (center - radius, center - radius,
             radius * 2, radius * 2),
            math.radians(85),
            math.radians(230),
            2,
        )

        planet = pygame.transform.rotate(planet, -18)

        rect = planet.get_rect(center=(center, center))
        result.blit(planet, rect)

        return result

    def update(self, dt):
        self.time += dt

        for star in self.stars:
            star[0] -= (3 + star[2] * 16) * dt

            if star[0] < 0:
                star[0] = WIDTH
                star[1] = self.rng.uniform(0, HEIGHT)

    def draw(self, surface):
        surface.blit(self.background, (0, 0))

        for x, y, depth, phase in self.stars:
            brightness = int(
                52
                + depth * 145
                + 28 * math.sin(self.time * 1.7 + phase)
            )

            brightness = max(15, min(255, brightness))

            color = (
                int(brightness * 0.77),
                int(brightness * 0.87),
                brightness,
            )

            position = (int(x), int(y))

            pygame.draw.circle(
                surface,
                color,
                position,
                2 if depth > 0.96 else 1,
            )

            if depth > 0.985:
                pygame.draw.line(
                    surface,
                    color,
                    (int(x) - 3, int(y)),
                    (int(x) + 3, int(y)),
                )

                pygame.draw.line(
                    surface,
                    color,
                    (int(x), int(y) - 3),
                    (int(x), int(y) + 3),
                )

        planet_y = 345 + int(
            math.sin(self.time * 0.35) * 5
        )

        planet_rect = self.planet.get_rect(
            center=(1000, planet_y)
        )

        surface.blit(self.planet, planet_rect)
