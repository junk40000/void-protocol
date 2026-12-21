"""Оборудование и декоративные объекты космического корабля."""

from dataclasses import dataclass
import math
import random

import pygame

from src.ui.background import create_glow


@dataclass
class RoomProp:
    """Отдельный объект игрового помещения."""

    kind: str
    image: pygame.Surface
    rect: pygame.Rect
    footprint: pygame.Rect


class RoomProps:
    """Управление оборудованием криогенного отсека."""

    def __init__(self, textures):
        self.textures = textures

        self.time = 0.0
        self.rng = random.Random(701)

        self.items = []
        self.bubbles = []
        self.sparks = []
        self.steam = []

        self.spark_timer = 0.0
        self.steam_timer = 0.0

        self.cyan_glow = create_glow(
            100, (20, 205, 245), 72
        )

        self.red_glow = create_glow(
            65, (250, 46, 65), 64
        )

        self.green_glow = create_glow(
            65, (40, 240, 153), 45
        )

        self.generator_glow = create_glow(
            105, (25, 186, 240), 90
        )

        self.terminal_glow = create_glow(
            70, (15, 208, 235), 43
        )

        self.spark_glow = create_glow(
            22, (255, 155, 58), 105
        )

        self._create_objects()
        self._create_bubbles()

        self.items.sort(key=lambda item: item.rect.bottom)

    def _add(self, kind, path, position, footprint):
        image = self.textures.load(
            f"images/props/{path}",
            scale=2,
        )

        rect = image.get_rect(midbottom=position)

        width, height = footprint

        collision = pygame.Rect(0, 0, width, height)
        collision.midbottom = (
            position[0],
            position[1] - 5,
        )

        item = RoomProp(kind, image, rect, collision)

        self.items.append(item)

        return item

    def _create_objects(self):
        self.capsule = self._add(
            "capsule",
            "cryogenic/capsule.png",
            (218, 348),
            (92, 105),
        )

        self.damaged_capsule = self._add(
            "capsule_damaged",
            "cryogenic/capsule_damaged.png",
            (354, 348),
            (92, 105),
        )

        self.terminal = self._add(
            "terminal",
            "machinery/terminal.png",
            (484, 306),
            (70, 46),
        )

        self.generator = self._add(
            "generator",
            "machinery/generator.png",
            (1070, 248),
            (124, 84),
        )

        self._add(
            "crate",
            "containers/crate_0.png",
            (158, 550),
            (80, 55),
        )

        self._add(
            "crate",
            "containers/crate_1.png",
            (250, 550),
            (80, 55),
        )

        self._add(
            "crate",
            "containers/crate_0.png",
            (204, 616),
            (80, 55),
        )

        self.medical = self._add(
            "medical",
            "containers/medical.png",
            (1090, 490),
            (84, 54),
        )

    def _create_bubbles(self):
        for _ in range(13):
            self.bubbles.append(
                {
                    "x": self.rng.uniform(-17, 17),
                    "y": self.rng.uniform(0, 85),
                    "speed": self.rng.uniform(7, 18),
                    "phase": self.rng.uniform(0, math.tau),
                    "size": self.rng.choice((1, 1, 2)),
                }
            )

    def _spawn_sparks(self):
        origin = (
            self.generator.rect.right - 9,
            self.generator.rect.bottom - 31,
        )

        for _ in range(self.rng.randint(3, 7)):
            self.sparks.append(
                {
                    "x": float(origin[0]),
                    "y": float(origin[1]),
                    "vx": self.rng.uniform(25, 105),
                    "vy": self.rng.uniform(-90, 15),
                    "life": self.rng.uniform(0.18, 0.52),
                }
            )

    def _spawn_steam(self):
        self.steam.append(
            {
                "x": float(
                    self.damaged_capsule.rect.centerx
                    + self.rng.randint(-11, 12)
                ),
                "y": float(
                    self.damaged_capsule.rect.top + 40
                ),
                "vx": self.rng.uniform(-9, 9),
                "vy": self.rng.uniform(-24, -12),
                "life": 1.6,
                "size": self.rng.randint(3, 6),
            }
        )

    def update(self, dt):
        """Обновление динамических эффектов оборудования."""

        self.time += dt

        for bubble in self.bubbles:
            bubble["y"] += bubble["speed"] * dt

            if bubble["y"] > 85:
                bubble["y"] = 0
                bubble["x"] = self.rng.uniform(-17, 17)

        self.spark_timer -= dt

        if self.spark_timer <= 0:
            self._spawn_sparks()
            self.spark_timer = self.rng.uniform(2.0, 5.0)

        for spark in self.sparks:
            spark["x"] += spark["vx"] * dt
            spark["y"] += spark["vy"] * dt
            spark["vy"] += 220 * dt
            spark["life"] -= dt

        self.sparks = [
            spark for spark in self.sparks
            if spark["life"] > 0
        ]

        self.steam_timer -= dt

        if self.steam_timer <= 0:
            self._spawn_steam()
            self.steam_timer = self.rng.uniform(0.13, 0.26)

        for particle in self.steam:
            particle["x"] += particle["vx"] * dt
            particle["y"] += particle["vy"] * dt
            particle["life"] -= dt
            particle["size"] += 4 * dt

        self.steam = [
            particle for particle in self.steam
            if particle["life"] > 0
        ]

    def _draw_cable(self, surface, points, color):
        shadow = [(x + 3, y + 4) for x, y in points]

        pygame.draw.lines(
            surface, (13, 24, 33), False, shadow, 7
        )

        pygame.draw.lines(
            surface, (7, 14, 21), False, points, 7
        )

        pygame.draw.lines(
            surface, color, False, points, 4
        )

        highlights = [
            (x - 1, y - 1) for x, y in points
        ]

        highlight = tuple(min(255, c + 18) for c in color)

        pygame.draw.lines(
            surface, highlight, False, highlights, 1
        )

    def _draw_cables(self, surface):
        # Кабель от криокапсул к терминалу.
        self._draw_cable(
            surface,
            [
                (352, 320),
                (380, 344),
                (411, 346),
                (433, 330),
                (452, 312),
                (480, 288),
            ],
            (42, 60, 68),
        )

        # Кабель питания первой капсулы.
        self._draw_cable(
            surface,
            [
                (219, 315),
                (193, 348),
                (162, 351),
                (132, 338),
                (120, 314),
                (120, 256),
                (105, 230),
                (65, 225),
            ],
            (37, 51, 59),
        )

        # Силовой кабель генератора.
        self._draw_cable(
            surface,
            [
                (1090, 219),
                (1125, 250),
                (1142, 281),
                (1140, 314),
                (1158, 338),
                (1190, 348),
                (1215, 348),
            ],
            (93, 61, 38),
        )

        self._draw_cable(
            surface,
            [
                (1050, 211),
                (1020, 242),
                (986, 254),
                (939, 244),
                (917, 220),
                (916, 166),
                (900, 136),
                (895, 106),
            ],
            (39, 55, 65),
        )

        # Металлические скобы кабелей.
        for x, y in (
            (120, 280),
            (415, 342),
            (1140, 300),
            (916, 190),
        ):
            pygame.draw.rect(
                surface,
                (16, 27, 36),
                (x - 6, y - 3, 12, 6),
            )

            pygame.draw.rect(
                surface,
                (77, 98, 110),
                (x - 5, y - 2, 10, 3),
            )

    def _draw_shadows(self, surface):
        for item in self.items:
            rect = item.rect

            width = rect.width + 26
            height = max(32, rect.height // 3)

            shadow = pygame.Surface(
                (width, height),
                pygame.SRCALPHA,
            )

            for offset, opacity in (
                (0, 28),
                (4, 39),
                (8, 55),
            ):
                pygame.draw.ellipse(
                    shadow,
                    (3, 9, 16, opacity),
                    (
                        offset,
                        offset // 2,
                        width - offset * 2,
                        height - offset,
                    ),
                )

            surface.blit(
                shadow,
                (
                    rect.centerx - width // 2 + 8,
                    rect.bottom - height // 2,
                ),
            )

    @staticmethod
    def _glow(surface, glow, position):
        surface.blit(
            glow,
            glow.get_rect(center=position),
        )

    def _draw_lighting(self, surface):
        self._glow(
            surface,
            self.cyan_glow,
            self.capsule.rect.center,
        )

        self._glow(
            surface,
            self.generator_glow,
            self.generator.rect.center,
        )

        self._glow(
            surface,
            self.terminal_glow,
            self.terminal.rect.center,
        )

        self._glow(
            surface,
            self.green_glow,
            self.medical.rect.center,
        )

        if math.sin(self.time * 3.5) > -0.15:
            self._glow(
                surface,
                self.red_glow,
                (
                    self.damaged_capsule.rect.centerx,
                    self.damaged_capsule.rect.top + 15,
                ),
            )

    def _draw_capsule_effects(self, surface):
        rect = self.capsule.rect

        for bubble in self.bubbles:
            x = (
                rect.centerx
                + bubble["x"]
                + math.sin(
                    self.time * 1.8 + bubble["phase"]
                ) * 2
            )

            y = rect.bottom - 50 - bubble["y"]

            pygame.draw.circle(
                surface,
                (123, 220, 232),
                (int(x), int(y)),
                bubble["size"],
                1,
            )

        # Аварийная индикация повреждённой капсулы.
        damaged = self.damaged_capsule.rect

        color = (
            (255, 74, 79)
            if math.sin(self.time * 3.5) > -0.15
            else (97, 35, 44)
        )

        pygame.draw.rect(
            surface,
            color,
            (
                damaged.left + 42,
                damaged.top + 6,
                24,
                4,
            ),
        )

    def _draw_terminal_effects(self, surface):
        rect = self.terminal.rect

        scan_y = rect.top + 14 + int(self.time * 21) % 35

        pygame.draw.line(
            surface,
            (61, 173, 184),
            (rect.left + 16, scan_y),
            (rect.left + 74, scan_y),
        )

        if int(self.time * 2) % 2 == 0:
            pygame.draw.rect(
                surface,
                (101, 255, 188),
                (rect.left + 66, rect.top + 42, 6, 2),
            )

    def _draw_generator_effects(self, surface):
        rect = self.generator.rect

        center = (
            rect.left + 68,
            rect.top + 60,
        )

        pulse = (math.sin(self.time * 3) + 1) / 2

        color = (
            int(85 + pulse * 90),
            int(210 + pulse * 40),
            255,
        )

        pygame.draw.circle(
            surface,
            color,
            center,
            5 + int(pulse * 3),
        )

        for index in range(4):
            angle = self.time * 1.5 + index * math.pi / 2

            x = center[0] + math.cos(angle) * 17
            y = center[1] + math.sin(angle) * 17

            pygame.draw.rect(
                surface,
                (164, 248, 255),
                (int(x) - 1, int(y) - 1, 3, 3),
            )

    def _draw_sparks(self, surface):
        for spark in self.sparks:
            x = int(spark["x"])
            y = int(spark["y"])

            self._glow(
                surface,
                self.spark_glow,
                (x, y),
            )

            pygame.draw.line(
                surface,
                (255, 181, 73),
                (x, y),
                (
                    int(x - spark["vx"] * 0.035),
                    int(y - spark["vy"] * 0.035),
                ),
                2,
            )

            pygame.draw.rect(
                surface,
                (255, 236, 158),
                (x, y, 2, 2),
            )

    def _draw_steam(self, surface):
        for particle in self.steam:
            size = max(2, int(particle["size"]))

            image = pygame.Surface(
                (size * 2, size * 2),
                pygame.SRCALPHA,
            )

            opacity = int(45 * particle["life"] / 1.6)

            pygame.draw.circle(
                image,
                (161, 211, 222, opacity),
                (size, size),
                size,
            )

            surface.blit(
                image,
                (
                    int(particle["x"]) - size,
                    int(particle["y"]) - size,
                ),
            )

    def draw(self, surface):
        """Отрисовка оборудования и визуальных эффектов."""

        self._draw_cables(surface)
        self._draw_shadows(surface)
        self._draw_lighting(surface)

        for item in self.items:
            surface.blit(item.image, item.rect)

        self._draw_capsule_effects(surface)
        self._draw_terminal_effects(surface)
        self._draw_generator_effects(surface)

        self._draw_sparks(surface)
        self._draw_steam(surface)
