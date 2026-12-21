"""Загрузка и кеширование шрифтов."""

import logging

import pygame

from src.core.settings import FONT_NAMES, MONO_FONT_NAMES


class FontManager:
    """Управляет шрифтами пользовательского интерфейса."""

    def __init__(self):
        self.cache = {}
        self.logger = logging.getLogger("void_protocol")

    def get(self, size, bold=False, mono=False):
        """Возвращает шрифт заданного размера."""

        key = (size, bold, mono)

        if key in self.cache:
            return self.cache[key]

        names = MONO_FONT_NAMES if mono else FONT_NAMES

        for name in names:
            path = pygame.font.match_font(name, bold=bold)

            if not path:
                continue

            try:
                font = pygame.font.Font(path, size)
                self.cache[key] = font
                return font

            except (OSError, pygame.error) as error:
                self.logger.warning(
                    "E009: Ошибка загрузки шрифта %s: %s",
                    name,
                    error,
                )

        self.logger.warning(
            "E009: Используется резервный шрифт Pygame."
        )

        font = pygame.font.Font(None, size)
        font.set_bold(bold)

        self.cache[key] = font

        return font

    def draw(
        self,
        surface,
        value,
        size,
        color,
        position,
        bold=False,
        center=False,
        mono=False,
    ):
        """Отрисовывает текст на поверхности."""

        font = self.get(size, bold, mono)
        image = font.render(str(value), True, color)

        if center:
            rect = image.get_rect(center=position)
        else:
            rect = image.get_rect(topleft=position)

        surface.blit(image, rect)

        return rect
