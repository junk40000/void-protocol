"""Загрузка и кеширование графических ресурсов."""

import logging

import pygame

from src.core.settings import ASSETS_DIR


class TextureManager:
    """Менеджер игровых текстур."""

    def __init__(self):
        self.cache = {}
        self.logger = logging.getLogger("void_protocol")

    def load(self, relative_path, scale=2):
        key = (relative_path, scale)

        if key in self.cache:
            return self.cache[key]

        path = ASSETS_DIR / relative_path

        try:
            image = pygame.image.load(path).convert_alpha()

            if scale != 1:
                image = pygame.transform.scale(
                    image,
                    (
                        int(image.get_width() * scale),
                        int(image.get_height() * scale),
                    ),
                )

        except (OSError, pygame.error) as error:
            self.logger.warning(
                "E001: Ошибка загрузки текстуры %s: %s",
                relative_path,
                error,
            )

            image = self._fallback()

        self.cache[key] = image

        return image

    def _fallback(self):
        """Резервное изображение отсутствующей текстуры."""

        image = pygame.Surface((64, 64))
        image.fill((47, 23, 55))

        pygame.draw.rect(
            image,
            (180, 45, 160),
            (0, 0, 32, 32),
        )

        pygame.draw.rect(
            image,
            (180, 45, 160),
            (32, 32, 32, 32),
        )

        return image

    def clear(self):
        self.cache.clear()
