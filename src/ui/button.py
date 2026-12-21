"""Интерактивные элементы интерфейса."""

import pygame

from src.core.settings import CYAN, GRAY, WHITE


def mix_color(first, second, amount):
    """Плавное смешивание двух цветов."""

    amount = max(0.0, min(1.0, amount))

    return tuple(
        int(a + (b - a) * amount)
        for a, b in zip(first, second)
    )


class Button:
    """Интерактивная кнопка с плавной подсветкой."""

    def __init__(self, x, y, width, height, label, index):
        self.rect = pygame.Rect(x, y, width, height)
        self.label = label
        self.index = index
        self.animation = 0.0

    def contains(self, position):
        return self.rect.collidepoint(position)

    def update(self, dt, selected):
        target = 1.0 if selected else 0.0

        self.animation += (
            target - self.animation
        ) * min(1.0, dt * 14)

    def draw(self, surface, fonts):
        rect = self.rect
        animation = self.animation

        background = mix_color(
            (10, 21, 34),
            (14, 55, 72),
            animation,
        )

        border = mix_color(
            (32, 54, 72),
            CYAN,
            animation,
        )

        label_color = mix_color(
            (152, 175, 196),
            WHITE,
            animation,
        )

        pygame.draw.rect(
            surface,
            background,
            rect,
            border_radius=4,
        )

        pygame.draw.rect(
            surface,
            border,
            rect,
            width=1,
            border_radius=4,
        )

        indicator_height = int(
            10 + (rect.height - 12) * animation
        )

        pygame.draw.rect(
            surface,
            border,
            (
                rect.x,
                rect.centery - indicator_height // 2,
                4,
                indicator_height,
            ),
        )

        fonts.draw(
            surface,
            f"{self.index:02d}",
            13,
            mix_color(GRAY, CYAN, animation),
            (rect.x + 20, rect.centery - 8),
            mono=True,
        )

        fonts.draw(
            surface,
            self.label,
            19,
            label_color,
            (
                rect.x + 64 + int(animation * 5),
                rect.centery - 12,
            ),
            bold=True,
        )

        if animation > 0.1:
            x = rect.right - 31 + int(animation * 5)
            y = rect.centery

            pygame.draw.lines(
                surface,
                border,
                False,
                [(x - 5, y - 6), (x + 1, y), (x - 5, y + 6)],
                2,
            )
