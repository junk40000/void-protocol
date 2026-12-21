"""Стартовая комната А-01 исследовательского корабля."""

import math
import random

import pygame

from src.core import settings as cfg
from src.core.textures import TextureManager
from src.ui.background import create_glow
from src.world.props import RoomProps


class Room:
    """Криогенный отсек первой палубы."""

    TILE_SIZE = 64
    COLUMNS = 18
    ROWS = 9

    FLOOR_X = 64
    FLOOR_Y = 106

    def __init__(self, fonts, seed=701):
        self.fonts = fonts
        self.textures = TextureManager()
        self.rng = random.Random(seed)

        self.time = 0.0

        self.bounds = pygame.Rect(
            self.FLOOR_X,
            self.FLOOR_Y,
            self.COLUMNS * self.TILE_SIZE,
            self.ROWS * self.TILE_SIZE,
        )

        self.spawn_position = pygame.Vector2(
            self.bounds.center
        )

        self.obstacles = []

        self.static_layer = pygame.Surface(
            cfg.RESOLUTION
        ).convert()

        self.static_layer.fill((5, 10, 17))

        self.light_layer = pygame.Surface(
            cfg.RESOLUTION,
            pygame.SRCALPHA,
        )

        self.lights = []
        self.dust = []

        self.door_rect = pygame.Rect(
            576,
            10,
            128,
            96,
        )

        self.cyan_glow = create_glow(
            145,
            (30, 166, 220),
            110,
        )

        self.small_glow = create_glow(
            64,
            (44, 210, 245),
            125,
        )

        self.red_glow = create_glow(
            105,
            (235, 37, 52),
            115,
        )

        self._build_floor()
        self._build_walls()
        self._build_floor_details()
        self._build_shadows()
        self._build_lighting()
        self._create_dust()

        self.props = RoomProps(self.textures)

    def _build_floor(self):
        """Создаёт плиточное покрытие помещения."""

        for row in range(self.ROWS):
            for column in range(self.COLUMNS):
                index = self.rng.randrange(6)

                texture = f"floor_{index}.png"

                if self.rng.random() < 0.035:
                    texture = "floor_damaged.png"

                if (column, row) in (
                    (2, 6),
                    (3, 6),
                    (14, 2),
                    (15, 2),
                    (11, 7),
                ):
                    texture = "floor_vent.png"

                if row == 0 and column in (7, 8, 9, 10):
                    texture = "floor_warning.png"

                image = self.textures.load(
                    f"tiles/floors/{texture}"
                )

                x = self.FLOOR_X + column * self.TILE_SIZE
                y = self.FLOOR_Y + row * self.TILE_SIZE

                self.static_layer.blit(
                    image,
                    (x, y),
                )

    def _build_walls(self):
        """Создаёт стены, технические модули и шлюз."""

        light_columns = (1, 5, 12, 16)
        pipe_columns = (2, 3, 10, 14, 15)
        vent_columns = (4, 7, 13)

        for column in range(self.COLUMNS):
            x = self.FLOOR_X + column * self.TILE_SIZE

            if column in (8, 9):
                continue

            if column in light_columns:
                texture = "wall_light.png"

                self.lights.append(
                    (x + 32, 53)
                )

            elif column in pipe_columns:
                texture = "wall_pipes.png"

            elif column in vent_columns:
                texture = "wall_vent.png"

            else:
                texture = "wall_basic.png"

            wall = self.textures.load(
                f"tiles/walls/{texture}"
            )

            self.static_layer.blit(
                wall,
                (x, 10),
            )

        door = self.textures.load(
            "tiles/doors/airlock_closed.png"
        )

        self.static_layer.blit(
            door,
            self.door_rect,
        )

        side = self.textures.load(
            "tiles/walls/wall_side.png"
        )

        right_side = pygame.transform.flip(
            side,
            True,
            False,
        )

        for row in range(self.ROWS):
            y = self.FLOOR_Y + row * self.TILE_SIZE

            self.static_layer.blit(
                side,
                (16, y),
            )

            self.static_layer.blit(
                right_side,
                (1216, y),
            )

        bottom = self.textures.load(
            "tiles/walls/wall_bottom.png"
        )

        for column in range(self.COLUMNS):
            x = self.FLOOR_X + column * self.TILE_SIZE

            self.static_layer.blit(
                bottom,
                (x, self.bounds.bottom),
            )

        # Угловые опорные конструкции.
        for left in (16, 1216):
            for top, height in ((10, 96), (682, 36)):
                rect = pygame.Rect(
                    left,
                    top,
                    48,
                    height,
                )

                pygame.draw.rect(
                    self.static_layer,
                    (24, 37, 51),
                    rect,
                )

                pygame.draw.rect(
                    self.static_layer,
                    (52, 75, 91),
                    rect,
                    3,
                )

                inner = rect.inflate(-14, -14)

                pygame.draw.rect(
                    self.static_layer,
                    (13, 25, 37),
                    inner,
                )

                if height > 50:
                    pygame.draw.line(
                        self.static_layer,
                        (66, 104, 127),
                        (left + 24, top + 14),
                        (left + 24, top + 80),
                        2,
                    )

    def _build_floor_details(self):
        """Добавляет разметку и маркировку отсека."""

        markings = pygame.Surface(
            cfg.RESOLUTION,
            pygame.SRCALPHA,
        )

        color = (132, 163, 174, 68)

        # Направляющие полосы центрального прохода.
        for x in (550, 728):
            for y in range(172, 640, 34):
                pygame.draw.line(
                    markings,
                    color,
                    (x, y),
                    (x, y + 17),
                    3,
                )

        # Стрелки направления к шлюзу.
        for y in (206, 238):
            pygame.draw.lines(
                markings,
                (117, 193, 198, 105),
                False,
                [
                    (618, y + 12),
                    (640, y),
                    (662, y + 12),
                ],
                4,
            )

        # Обозначение стартового отсека.
        title_font = self.fonts.get(
            64,
            bold=True,
            mono=True,
        )

        title = title_font.render(
            "A-01",
            True,
            (142, 171, 185),
        )

        title.set_alpha(52)

        markings.blit(
            title,
            (830, 530),
        )

        small_font = self.fonts.get(
            15,
            mono=True,
        )

        subtitle = small_font.render(
            "CRYOGENIC SECTOR",
            True,
            (133, 173, 187),
        )

        subtitle.set_alpha(72)

        markings.blit(
            subtitle,
            (836, 606),
        )

        # Разметка грузовой зоны.
        for x, y, dx, dy in (
            (148, 180, 1, 1),
            (425, 180, -1, 1),
            (148, 362, 1, -1),
            (425, 362, -1, -1),
        ):
            pygame.draw.line(
                markings,
                (203, 171, 101, 115),
                (x, y),
                (x + dx * 28, y),
                3,
            )

            pygame.draw.line(
                markings,
                (203, 171, 101, 115),
                (x, y),
                (x, y + dy * 28),
                3,
            )

        self.static_layer.blit(markings, (0, 0))

    def _build_shadows(self):
        """Создаёт мягкое затемнение у стен."""

        shadow = pygame.Surface(
            cfg.RESOLUTION,
            pygame.SRCALPHA,
        )

        for offset in range(55):
            alpha = int(
                145 * (1 - offset / 55) ** 2
            )

            pygame.draw.line(
                shadow,
                (2, 7, 15, alpha),
                (64, 106 + offset),
                (1215, 106 + offset),
            )

        for offset in range(35):
            alpha = int(
                120 * (1 - offset / 35) ** 2
            )

            pygame.draw.line(
                shadow,
                (2, 7, 15, alpha),
                (64 + offset, 106),
                (64 + offset, 681),
            )

            pygame.draw.line(
                shadow,
                (2, 7, 15, alpha),
                (1215 - offset, 106),
                (1215 - offset, 681),
            )

            pygame.draw.line(
                shadow,
                (2, 7, 15, alpha),
                (64, 681 - offset),
                (1215, 681 - offset),
            )

        self.static_layer.blit(shadow, (0, 0))

    def _build_lighting(self):
        """Создаёт основной слой освещения помещения."""

        self.light_layer.fill((0, 0, 0, 0))

        for index, (x, y) in enumerate(self.lights):
            if index == 2:
                continue

            self.light_layer.blit(
                self.cyan_glow,
                (x - 145, y - 100),
            )

            self.light_layer.blit(
                self.small_glow,
                (x - 64, y - 64),
            )

    def _create_dust(self):
        """Создаёт частицы пыли в воздухе."""

        for _ in range(40):
            self.dust.append([
                self.rng.uniform(90, 1190),
                self.rng.uniform(120, 670),
                self.rng.uniform(3, 10),
                self.rng.uniform(0, math.tau),
            ])

    def update(self, dt):
        self.time += dt
        self.props.update(dt)

        for particle in self.dust:
            particle[1] -= particle[2] * dt

            particle[0] += (
                math.sin(
                    self.time * 0.6 + particle[3]
                ) * dt * 3
            )

            if particle[1] < 110:
                particle[1] = 670
                particle[0] = self.rng.uniform(90, 1190)

    def draw(self, surface):
        """Отрисовка игровой комнаты."""

        surface.blit(self.static_layer, (0, 0))
        surface.blit(self.light_layer, (0, 0))

        # Неисправная лампа.
        if len(self.lights) >= 3:
            x, y = self.lights[2]

            flicker = (
                math.sin(self.time * 3.2)
                + math.sin(self.time * 13.7) * 0.3
            )

            if flicker > -0.83:
                surface.blit(
                    self.cyan_glow,
                    (x - 145, y - 100),
                )

                surface.blit(
                    self.small_glow,
                    (x - 64, y - 64),
                )

            else:
                pygame.draw.rect(
                    surface,
                    (19, 51, 68),
                    (x - 18, y - 4, 36, 8),
                )

        # Аварийная подсветка шлюза.
        pulse = (
            0.5 + 0.5 * math.sin(self.time * 2.4)
        )

        self.red_glow.set_alpha(
            int(85 + pulse * 160)
        )

        surface.blit(
            self.red_glow,
            (535, -81),
        )

        pygame.draw.rect(
            surface,
            (
                int(140 + pulse * 110),
                45,
                57,
            ),
            (624, 22, 32, 4),
        )

        # Оборудование криогенного отсека.
        self.props.draw(surface)

        # Мелкие плавающие частицы.
        for x, y, speed, phase in self.dust:
            brightness = int(
                88 + 34 * math.sin(self.time + phase)
            )

            pygame.draw.circle(
                surface,
                (
                    brightness - 18,
                    brightness,
                    brightness + 12,
                ),
                (int(x), int(y)),
                1,
            )
