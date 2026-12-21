"""Графический интерфейс настроек Void Protocol."""

import pygame

from src.core import settings as cfg
from src.core.config_manager import DEFAULT_CONFIG, FPS_OPTIONS


class SettingsMenu:
    """Панель пользовательских параметров."""

    ROWS = (
        ("fullscreen", "Полноэкранный режим"),
        ("fps_limit", "Ограничение FPS"),
        ("show_fps", "Отображать FPS"),
        ("background_animation", "Анимация фона"),
        ("master_volume", "Общая громкость"),
    )

    ROW_Y = (220, 276, 332, 388, 490)

    def __init__(self, fonts, audio):
        self.fonts = fonts
        self.audio = audio

        self.values = DEFAULT_CONFIG.copy()
        self.initial_values = self.values.copy()

        self.selected = 0
        self.dragging = False
        self.message = ""

        self.panel = pygame.Rect(230, 64, 820, 592)

        self.rows = [
            pygame.Rect(270, y - 22, 740, 46)
            for y in self.ROW_Y
        ]

        self.slider = pygame.Rect(
            681, 480, 235, 20
        )

        self.buttons = [
            pygame.Rect(270, 574, 190, 48),
            pygame.Rect(586, 574, 172, 48),
            pygame.Rect(774, 574, 236, 48),
        ]

        self.button_labels = (
            "СБРОСИТЬ",
            "НАЗАД",
            "ПРИМЕНИТЬ",
        )

        self.overlay = pygame.Surface(
            cfg.RESOLUTION,
            pygame.SRCALPHA,
        )

        self.overlay.fill((2, 5, 13, 205))

    def open(self, values):
        self.values = values.copy()
        self.initial_values = values.copy()

        self.selected = 0
        self.dragging = False
        self.message = ""

    def set_selected(self, index):
        if index != self.selected:
            self.selected = index
            self.audio.play("hover")

    def change_value(self, direction=1):
        if self.selected >= len(self.ROWS):
            return

        key = self.ROWS[self.selected][0]

        if key == "fps_limit":
            index = FPS_OPTIONS.index(
                self.values[key]
            )

            index = (
                index + direction
            ) % len(FPS_OPTIONS)

            self.values[key] = FPS_OPTIONS[index]

        elif key == "master_volume":
            self.values[key] = max(
                0,
                min(
                    100,
                    self.values[key] + direction * 5,
                ),
            )

            self.audio.set_volume(
                self.values[key]
            )

            self.audio.play("volume")
            return

        else:
            self.values[key] = not self.values[key]

        self.audio.play("confirm")

    def change_slider(self, x):
        ratio = (
            x - self.slider.left
        ) / self.slider.width

        ratio = max(0.0, min(1.0, ratio))

        value = round(ratio * 100)

        self.values["master_volume"] = value

        self.audio.set_volume(value)

    def activate(self):
        if self.selected < 5:
            self.change_value()
            return None

        if self.selected == 5:
            self.values = DEFAULT_CONFIG.copy()

            self.audio.set_volume(
                self.values["master_volume"]
            )

            self.audio.play("confirm")
            self.message = "Выбраны стандартные настройки"

        elif self.selected == 6:
            self.audio.set_volume(
                self.initial_values["master_volume"]
            )

            self.audio.play("back")
            return "cancel"

        elif self.selected == 7:
            self.audio.play("confirm")
            return "apply"

        return None

    def handle_key(self, key):
        if key == pygame.K_ESCAPE:
            self.audio.set_volume(
                self.initial_values["master_volume"]
            )

            self.audio.play("back")
            return "cancel"

        if key in (pygame.K_UP, pygame.K_w):
            self.set_selected(
                (self.selected - 1) % 8
            )

        elif key in (pygame.K_DOWN, pygame.K_s):
            self.set_selected(
                (self.selected + 1) % 8
            )

        elif key in (pygame.K_LEFT, pygame.K_a):
            if self.selected < 5:
                self.change_value(-1)
            else:
                self.set_selected(
                    5 + (self.selected - 6) % 3
                )

        elif key in (pygame.K_RIGHT, pygame.K_d):
            if self.selected < 5:
                self.change_value(1)
            else:
                self.set_selected(
                    5 + (self.selected - 4) % 3
                )

        elif key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
        ):
            return self.activate()

        return None

    def handle_mouse(self, event, position):
        x, y = position

        if event.type == pygame.MOUSEMOTION:
            if self.dragging:
                self.change_slider(x)
                return None

            for index, row in enumerate(self.rows):
                if row.collidepoint(position):
                    self.set_selected(index)
                    return None

            for index, button in enumerate(self.buttons):
                if button.collidepoint(position):
                    self.set_selected(index + 5)
                    return None

        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):
            if self.slider.inflate(20, 20).collidepoint(
                position
            ):
                self.set_selected(4)
                self.dragging = True
                self.change_slider(x)

                return None

            for index, row in enumerate(self.rows):
                if row.collidepoint(position):
                    self.set_selected(index)

                    if index == 1:
                        self.change_value(
                            -1 if x < 870 else 1
                        )

                    elif index == 4:
                        self.audio.play("volume")

                    else:
                        self.change_value()

                    return None

            for index, button in enumerate(self.buttons):
                if button.collidepoint(position):
                    self.set_selected(index + 5)
                    return self.activate()

        elif (
            event.type == pygame.MOUSEBUTTONUP
            and event.button == 1
        ):
            if self.dragging:
                self.dragging = False
                self.audio.play("volume")

        return None

    def text(
        self,
        surface,
        value,
        size,
        color,
        x,
        y,
        bold=False,
        center=False,
        mono=False,
    ):
        self.fonts.draw(
            surface,
            value,
            size,
            color,
            (x, y),
            bold=bold,
            center=center,
            mono=mono,
        )

    def draw_switch(self, surface, enabled, y):
        rect = pygame.Rect(902, y - 13, 68, 26)

        color = (
            (16, 87, 88)
            if enabled
            else (36, 49, 65)
        )

        pygame.draw.rect(
            surface,
            color,
            rect,
            border_radius=13,
        )

        pygame.draw.rect(
            surface,
            cfg.CYAN if enabled else cfg.DARK_GRAY,
            rect,
            1,
            border_radius=13,
        )

        circle_x = (
            rect.right - 14
            if enabled
            else rect.left + 14
        )

        pygame.draw.circle(
            surface,
            cfg.CYAN if enabled else cfg.GRAY,
            (circle_x, y),
            9,
        )

        self.text(
            surface,
            "ВКЛ" if enabled else "ВЫКЛ",
            14,
            cfg.CYAN if enabled else cfg.GRAY,
            850,
            y,
            center=True,
            mono=True,
        )

    def draw_slider(self, surface):
        volume = self.values["master_volume"]

        y = self.slider.centery
        x = self.slider.left

        filled = int(
            self.slider.width * volume / 100
        )

        pygame.draw.rect(
            surface,
            (39, 56, 74),
            (x, y - 3, self.slider.width, 6),
            border_radius=3,
        )

        if filled > 0:
            pygame.draw.rect(
                surface,
                cfg.CYAN,
                (x, y - 3, filled, 6),
                border_radius=3,
            )

        pygame.draw.circle(
            surface,
            (18, 84, 105),
            (x + filled, y),
            11,
        )

        pygame.draw.circle(
            surface,
            cfg.CYAN,
            (x + filled, y),
            7,
        )

        self.text(
            surface,
            f"{volume}%",
            16,
            cfg.WHITE,
            962,
            y,
            center=True,
            mono=True,
        )

    def draw(self, surface):
        surface.blit(self.overlay, (0, 0))

        pygame.draw.rect(
            surface,
            (10, 19, 32),
            self.panel,
            border_radius=8,
        )

        pygame.draw.rect(
            surface,
            (41, 85, 109),
            self.panel,
            1,
            border_radius=8,
        )

        pygame.draw.line(
            surface,
            cfg.CYAN,
            (251, 65),
            (430, 65),
            3,
        )

        self.text(
            surface,
            "НАСТРОЙКИ",
            32,
            cfg.WHITE,
            273,
            92,
            bold=True,
        )

        self.text(
            surface,
            "SYSTEM CONFIG  //  01",
            14,
            cfg.GRAY,
            824,
            108,
            mono=True,
        )

        pygame.draw.line(
            surface,
            cfg.DARK_GRAY,
            (270, 148),
            (1010, 148),
        )

        self.text(
            surface,
            "01   ГРАФИКА",
            14,
            cfg.CYAN,
            276,
            164,
            mono=True,
        )

        self.text(
            surface,
            "02   ЗВУК",
            14,
            cfg.CYAN,
            276,
            433,
            mono=True,
        )

        for index, (key, label) in enumerate(self.ROWS):
            y = self.ROW_Y[index]
            row = self.rows[index]

            selected = index == self.selected

            pygame.draw.rect(
                surface,
                (17, 43, 59) if selected
                else (14, 26, 41),
                row,
                border_radius=4,
            )

            if selected:
                pygame.draw.rect(
                    surface,
                    cfg.CYAN,
                    (row.x, row.y + 5, 3, row.height - 10),
                )

            self.text(
                surface,
                label,
                18,
                cfg.WHITE if selected else (167, 187, 205),
                294,
                y - 11,
            )

            if key == "fps_limit":
                self.text(
                    surface,
                    "<",
                    22,
                    cfg.CYAN,
                    810,
                    y,
                    center=True,
                )

                self.text(
                    surface,
                    str(self.values[key]),
                    18,
                    cfg.WHITE,
                    888,
                    y,
                    center=True,
                    mono=True,
                )

                self.text(
                    surface,
                    ">",
                    22,
                    cfg.CYAN,
                    961,
                    y,
                    center=True,
                )

            elif key == "master_volume":
                self.draw_slider(surface)

            else:
                self.draw_switch(
                    surface,
                    self.values[key],
                    y,
                )

        pygame.draw.line(
            surface,
            cfg.DARK_GRAY,
            (270, 544),
            (1010, 544),
        )

        if self.message:
            self.text(
                surface,
                self.message,
                13,
                cfg.ORANGE,
                275,
                520,
            )

        for index, rect in enumerate(self.buttons):
            selected = self.selected == index + 5

            border = (
                cfg.CYAN
                if selected
                else (42, 80, 103)
            )

            fill = (
                (16, 65, 80)
                if selected
                else (15, 30, 46)
            )

            pygame.draw.rect(
                surface,
                fill,
                rect,
                border_radius=4,
            )

            pygame.draw.rect(
                surface,
                border,
                rect,
                1,
                border_radius=4,
            )

            self.text(
                surface,
                self.button_labels[index],
                16,
                cfg.WHITE if selected else cfg.GRAY,
                rect.centerx,
                rect.centery,
                bold=True,
                center=True,
            )
