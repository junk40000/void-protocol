"""Основной игровой цикл Void Protocol."""

import logging
import math

import pygame

from src import __version__
from src.core import settings as cfg
from src.core.fonts import FontManager
from src.core.states import GameState
from src.ui.background import SpaceBackground
from src.ui.button import Button
from src.ui.menu_ship import MenuShip
from src.ui.settings_menu import SettingsMenu
from src.core.config_manager import ConfigManager
from src.core.audio import AudioManager


class Game:
    """Основное игровое приложение."""

    def __init__(self):
        self.logger = logging.getLogger("void_protocol")

        pygame.display.init()
        pygame.font.init()

        self.audio_enabled = False

        try:
            pygame.mixer.init()
            self.audio_enabled = True
            self.logger.info("Аудиосистема инициализирована.")

        except pygame.error as error:
            self.logger.warning(
                "E006: Запуск без звука: %s",
                error,
            )

        self.window = pygame.display.set_mode(
            cfg.RESOLUTION,
            pygame.RESIZABLE,
        )

        pygame.display.set_caption(
            f"{cfg.GAME_TITLE} — {cfg.GAME_SUBTITLE}"
        )

        self.canvas = pygame.Surface(cfg.RESOLUTION)
        self.clock = pygame.time.Clock()
        self.fonts = FontManager()

        self.config_manager = ConfigManager()
        self.config = self.config_manager.load()

        self.audio = AudioManager(
            self.config["master_volume"]
        )

        self.settings_menu = SettingsMenu(
            self.fonts,
            self.audio,
        )

        self.running = True
        self.fullscreen = False
        self.windowed_size = cfg.RESOLUTION
        self.show_fps = self.config["show_fps"]
        self.show_controls = False

        self.state = GameState.LOADING
        self.time = 0.0
        self.loading_time = 0.0

        self.background = SpaceBackground()
        self.menu_ship = MenuShip()

        self.selected_button = 0

        self.buttons = [
            Button(96, 330, 360, 56, "НАЧАТЬ ИГРУ", 1),
            Button(96, 396, 360, 56, "УПРАВЛЕНИЕ", 2),
            Button(96, 462, 360, 56, "НАСТРОЙКИ", 3),
            Button(96, 528, 360, 56, "ВЫХОД", 4),
        ]

        if self.config["fullscreen"]:
            self.toggle_fullscreen()

            if not self.fullscreen:
                self.config["fullscreen"] = False
                self.config_manager.save(self.config)

        self.overlay = pygame.Surface(
            cfg.RESOLUTION,
            pygame.SRCALPHA,
        )

        self.overlay.fill((2, 5, 12, 200))

        self.logger.info(
            "Игровое ядро запущено. Версия: %s",
            __version__,
        )

    def change_state(self, state):
        """Переключает состояние приложения."""

        self.logger.info(
            "Состояние: %s -> %s",
            self.state.name,
            state.name,
        )

        self.state = state
        self.show_controls = False

        if state == GameState.EXIT:
            self.running = False

    def viewport(self):
        """Расчёт области отображения с сохранением пропорций."""

        width, height = self.window.get_size()

        scale = min(
            width / cfg.WIDTH,
            height / cfg.HEIGHT,
        )

        scaled_width = max(1, int(cfg.WIDTH * scale))
        scaled_height = max(1, int(cfg.HEIGHT * scale))

        return pygame.Rect(
            (width - scaled_width) // 2,
            (height - scaled_height) // 2,
            scaled_width,
            scaled_height,
        )

    def mouse_position(self, position):
        """Перевод координат мыши в игровые координаты."""

        viewport = self.viewport()

        return (
            (position[0] - viewport.x)
            * cfg.WIDTH / viewport.width,

            (position[1] - viewport.y)
            * cfg.HEIGHT / viewport.height,
        )

    def toggle_fullscreen(self):
        """Переключение полноэкранного режима."""

        try:
            if not self.fullscreen:
                self.windowed_size = self.window.get_size()

                self.window = pygame.display.set_mode(
                    (0, 0),
                    pygame.FULLSCREEN,
                )

                self.fullscreen = True

            else:
                self.window = pygame.display.set_mode(
                    self.windowed_size,
                    pygame.RESIZABLE,
                )

                self.fullscreen = False

        except pygame.error as error:
            self.logger.warning(
                "E008: Ошибка полноэкранного режима: %s",
                error,
            )

            self.window = pygame.display.set_mode(
                cfg.RESOLUTION,
                pygame.RESIZABLE,
            )

            self.fullscreen = False

    def activate_button(self, index):
        """Действия кнопок главного меню."""

        self.audio.play("confirm")

        if index == 0:
            self.change_state(GameState.PLAYING)

        elif index == 1:
            self.show_controls = True

        elif index == 2:
            self.config["show_fps"] = self.show_fps
            self.config["fullscreen"] = self.fullscreen

            self.settings_menu.open(self.config)
            self.change_state(GameState.SETTINGS)

        elif index == 3:
            self.change_state(GameState.EXIT)

    def handle_settings_action(self, action):
        """Обработка применения и отмены настроек."""

        if action == "cancel":
            self.change_state(GameState.MAIN_MENU)
            return

        if action != "apply":
            return

        values = self.settings_menu.values.copy()
        old_fullscreen = self.fullscreen

        if values["fullscreen"] != self.fullscreen:
            self.toggle_fullscreen()

        values["fullscreen"] = self.fullscreen

        if not self.config_manager.save(values):
            if old_fullscreen != self.fullscreen:
                self.toggle_fullscreen()

            self.settings_menu.message = (
                "Ошибка сохранения настроек"
            )

            return

        self.config = values

        self.show_fps = values["show_fps"]

        self.audio.set_volume(
            values["master_volume"]
        )

        self.logger.info(
            "Пользовательские настройки применены."
        )

        self.change_state(GameState.MAIN_MENU)

    def handle_key(self, key):
        """Обработка нажатий клавиш."""

        if self.state == GameState.SETTINGS:
            action = self.settings_menu.handle_key(key)
            self.handle_settings_action(action)
            return

        if key == pygame.K_F11:
            self.toggle_fullscreen()
            self.config["fullscreen"] = self.fullscreen
            self.config_manager.save(self.config)
            return

        if key == pygame.K_F3:
            self.show_fps = not self.show_fps
            self.config["show_fps"] = self.show_fps
            self.config_manager.save(self.config)
            return

        if self.state == GameState.LOADING:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.change_state(GameState.MAIN_MENU)
            return

        if self.state == GameState.MAIN_MENU:
            if self.show_controls:
                if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                    self.show_controls = False
                return

            if key in (pygame.K_UP, pygame.K_w):
                self.audio.play("hover")

                self.selected_button = (
                    self.selected_button - 1
                ) % len(self.buttons)

            elif key in (pygame.K_DOWN, pygame.K_s):
                self.audio.play("hover")

                self.selected_button = (
                    self.selected_button + 1
                ) % len(self.buttons)

            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.activate_button(self.selected_button)

            elif key == pygame.K_ESCAPE:
                self.change_state(GameState.EXIT)

        elif self.state == GameState.PLAYING:
            if key == pygame.K_ESCAPE:
                self.change_state(GameState.PAUSED)

        elif self.state == GameState.PAUSED:
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.change_state(GameState.PLAYING)

            elif key == pygame.K_m:
                self.change_state(GameState.MAIN_MENU)

    def handle_events(self):
        """Обработка событий окна и пользовательского ввода."""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.change_state(GameState.EXIT)

            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

            elif event.type == pygame.WINDOWFOCUSLOST:
                if self.state == GameState.PLAYING:
                    self.change_state(GameState.PAUSED)

            elif (
                self.state == GameState.SETTINGS
                and event.type in (
                    pygame.MOUSEMOTION,
                    pygame.MOUSEBUTTONDOWN,
                    pygame.MOUSEBUTTONUP,
                )
            ):
                position = self.mouse_position(event.pos)

                action = self.settings_menu.handle_mouse(
                    event,
                    position,
                )

                self.handle_settings_action(action)

            elif event.type == pygame.MOUSEMOTION:
                if (
                    self.state == GameState.MAIN_MENU
                    and not self.show_controls
                ):
                    position = self.mouse_position(event.pos)

                    for index, button in enumerate(self.buttons):
                        if button.contains(position):
                            if index != self.selected_button:
                                self.audio.play("hover")

                            self.selected_button = index
                            break

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button != 1:
                    continue

                if self.state == GameState.MAIN_MENU:
                    if self.show_controls:
                        self.show_controls = False
                        continue

                    position = self.mouse_position(event.pos)

                    for index, button in enumerate(self.buttons):
                        if button.contains(position):
                            self.activate_button(index)
                            break

    def update(self, dt):
        """Обновление игровых объектов."""

        if self.state == GameState.PAUSED:
            return

        self.time += dt

        if self.state in (
            GameState.LOADING,
            GameState.MAIN_MENU,
            GameState.SETTINGS,
        ):
            if self.config["background_animation"]:
                self.background.update(dt)
                self.menu_ship.update(dt)

        if self.state == GameState.LOADING:
            self.loading_time += dt

            if self.loading_time >= 2.4:
                self.change_state(GameState.MAIN_MENU)

        elif self.state == GameState.MAIN_MENU:
            for index, button in enumerate(self.buttons):
                button.update(
                    dt,
                    index == self.selected_button,
                )

    def text(
        self,
        value,
        size,
        color,
        x,
        y,
        bold=False,
        center=False,
        mono=False,
    ):
        return self.fonts.draw(
            self.canvas,
            value,
            size,
            color,
            (x, y),
            bold=bold,
            center=center,
            mono=mono,
        )

    def draw_logo(self, x, y, scale=1):
        """Геометрический знак космической экспедиции."""

        points = [
            (0, -22),
            (22, 16),
            (8, 11),
            (0, -3),
            (-8, 11),
            (-22, 16),
        ]

        points = [
            (int(x + px * scale), int(y + py * scale))
            for px, py in points
        ]

        pygame.draw.polygon(
            self.canvas,
            cfg.CYAN,
            points,
            width=max(1, int(3 * scale)),
        )

        pygame.draw.circle(
            self.canvas,
            cfg.CYAN,
            (x, y + int(12 * scale)),
            max(1, int(3 * scale)),
        )

    def draw_loading(self):
        self.canvas.fill(cfg.BACKGROUND)

        self.draw_logo(640, 244, 2.2)

        self.text(
            "VOID PROTOCOL",
            44,
            cfg.WHITE,
            640,
            340,
            bold=True,
            center=True,
        )

        self.text(
            "ИНИЦИАЛИЗАЦИЯ СИСТЕМЫ",
            16,
            cfg.GRAY,
            640,
            405,
            center=True,
            mono=True,
        )

        progress = min(1.0, self.loading_time / 2.4)

        pygame.draw.rect(
            self.canvas,
            (19, 35, 49),
            (430, 438, 420, 5),
        )

        pygame.draw.rect(
            self.canvas,
            cfg.CYAN,
            (430, 438, int(420 * progress), 5),
        )

        self.text(
            f"{int(progress * 100):03d}%",
            13,
            cfg.CYAN,
            640,
            468,
            center=True,
            mono=True,
        )

    def draw_menu(self):
        self.background.draw(self.canvas)
        self.menu_ship.draw(self.canvas)

        # Верхняя панель
        pygame.draw.line(
            self.canvas,
            (37, 66, 88),
            (70, 78),
            (1210, 78),
        )

        pygame.draw.line(
            self.canvas,
            cfg.CYAN,
            (70, 78),
            (220, 78),
            2,
        )

        self.draw_logo(94, 46, 0.65)

        self.text(
            "HELIOS-7  /  SECURITY DIVISION",
            13,
            cfg.GRAY,
            124,
            38,
            mono=True,
        )

        pulse = int(
            180 + 55 * math.sin(self.time * 2.5)
        )

        pygame.draw.circle(
            self.canvas,
            (54, pulse, 148),
            (1038, 47),
            4,
        )

        self.text(
            "СИСТЕМА АКТИВНА",
            13,
            cfg.GREEN,
            1053,
            38,
            mono=True,
        )

        # Название проекта
        self.text(
            "VOID",
            78,
            cfg.WHITE,
            89,
            104,
            bold=True,
        )

        self.text(
            "PROTOCOL",
            78,
            cfg.CYAN,
            89,
            184,
            bold=True,
        )

        self.text(
            "П Р О Т О К О Л   « Б Е З Д Н А »",
            15,
            cfg.GRAY,
            98,
            286,
            mono=True,
        )

        for button in self.buttons:
            button.draw(self.canvas, self.fonts)

        # Информация о планете
        pygame.draw.line(
            self.canvas,
            (62, 115, 143),
            (880, 502),
            (814, 568),
        )

        pygame.draw.line(
            self.canvas,
            (62, 115, 143),
            (814, 568),
            (680, 568),
        )

        self.text(
            "СЕКТОР 07",
            13,
            cfg.CYAN,
            680,
            577,
            mono=True,
        )

        self.text(
            "Орбита Кеплер-186",
            15,
            cfg.GRAY,
            680,
            598,
        )

        # Нижняя панель
        pygame.draw.line(
            self.canvas,
            (37, 66, 88),
            (70, 647),
            (1210, 647),
        )

        self.text(
            f"DEV BUILD  //  {__version__}",
            13,
            cfg.GRAY,
            76,
            667,
            mono=True,
        )

        self.text(
            "F11  ПОЛНЫЙ ЭКРАН",
            13,
            cfg.GRAY,
            1035,
            667,
            mono=True,
        )

        if self.show_controls:
            self.draw_controls()

    def draw_controls(self):
        self.canvas.blit(self.overlay, (0, 0))

        panel = pygame.Rect(380, 145, 520, 430)

        pygame.draw.rect(
            self.canvas,
            cfg.PANEL,
            panel,
            border_radius=8,
        )

        pygame.draw.rect(
            self.canvas,
            cfg.CYAN_DARK,
            panel,
            1,
            border_radius=8,
        )

        self.text(
            "УПРАВЛЕНИЕ",
            29,
            cfg.WHITE,
            640,
            204,
            bold=True,
            center=True,
        )

        controls = [
            ("W / S", "Выбор пункта меню"),
            ("ENTER", "Подтверждение"),
            ("ЛКМ", "Нажатие кнопки"),
            ("ESC", "Пауза / назад"),
            ("M", "В меню из паузы"),
            ("F3", "Счётчик FPS"),
            ("F11", "Полный экран"),
        ]

        for index, (key, action) in enumerate(controls):
            y = 251 + index * 34

            self.text(
                key, 16, cfg.CYAN, 429, y, mono=True
            )

            self.text(
                action, 16, cfg.WHITE, 566, y
            )

        self.text(
            "ESC  —  ЗАКРЫТЬ",
            14,
            cfg.GRAY,
            640,
            532,
            center=True,
            mono=True,
        )

    def draw_gameplay(self):
        """Временная сцена для проверки игрового ядра."""

        self.canvas.fill((8, 13, 23))

        room = pygame.Rect(115, 112, 1050, 496)

        pygame.draw.rect(
            self.canvas,
            (24, 35, 48),
            room,
            border_radius=8,
        )

        # Сетка металлического пола
        for x in range(room.left, room.right, 50):
            pygame.draw.line(
                self.canvas,
                (31, 45, 59),
                (x, room.top),
                (x, room.bottom),
            )

        for y in range(room.top, room.bottom, 50):
            pygame.draw.line(
                self.canvas,
                (31, 45, 59),
                (room.left, y),
                (room.right, y),
            )

        pygame.draw.rect(
            self.canvas,
            (53, 77, 98),
            room,
            9,
            border_radius=8,
        )

        for x in (165, 450, 735, 1020):
            pygame.draw.rect(
                self.canvas,
                cfg.CYAN_DARK,
                (x, room.top + 3, 80, 4),
            )

            pygame.draw.rect(
                self.canvas,
                cfg.CYAN_DARK,
                (x, room.bottom - 7, 80, 4),
            )

        self.text(
            "ПАЛУБА 01",
            22,
            cfg.WHITE,
            115,
            43,
            bold=True,
        )

        self.text(
            "ЖИЛОЙ СЕКТОР",
            15,
            cfg.GRAY,
            116,
            75,
            mono=True,
        )

        self.draw_logo(640, 292, 1.6)

        self.text(
            "ИГРОВОЕ ЯДРО АКТИВНО",
            25,
            cfg.WHITE,
            640,
            366,
            bold=True,
            center=True,
        )

        self.text(
            "Тестовая сцена  /  Персонаж ещё не добавлен",
            16,
            cfg.GRAY,
            640,
            413,
            center=True,
        )

        self.text(
            "ESC  —  ПАУЗА",
            15,
            cfg.CYAN,
            640,
            659,
            center=True,
            mono=True,
        )

    def draw_pause(self):
        self.draw_gameplay()
        self.canvas.blit(self.overlay, (0, 0))

        panel = pygame.Rect(405, 222, 470, 276)

        pygame.draw.rect(
            self.canvas,
            cfg.PANEL,
            panel,
            border_radius=8,
        )

        pygame.draw.rect(
            self.canvas,
            cfg.CYAN_DARK,
            panel,
            1,
            border_radius=8,
        )

        self.text(
            "ПАУЗА",
            44,
            cfg.WHITE,
            640,
            293,
            bold=True,
            center=True,
        )

        self.text(
            "ESC / ENTER — Продолжить",
            18,
            cfg.CYAN,
            640,
            371,
            center=True,
        )

        self.text(
            "M — Главное меню",
            18,
            cfg.GRAY,
            640,
            415,
            center=True,
        )

    def render(self):
        """Отрисовка текущего состояния игры."""

        if self.state == GameState.LOADING:
            self.draw_loading()

        elif self.state == GameState.MAIN_MENU:
            self.draw_menu()

        elif self.state == GameState.SETTINGS:
            self.draw_menu()
            self.settings_menu.draw(self.canvas)

        elif self.state == GameState.PLAYING:
            self.draw_gameplay()

        elif self.state == GameState.PAUSED:
            self.draw_pause()

        if self.show_fps:
            self.text(
                f"FPS: {self.clock.get_fps():.0f}",
                15,
                cfg.GREEN,
                10,
                8,
                mono=True,
            )

        viewport = self.viewport()

        self.window.fill((0, 0, 0))

        if viewport.size == cfg.RESOLUTION:
            self.window.blit(self.canvas, viewport.topleft)

        else:
            scaled = pygame.transform.scale(
                self.canvas,
                viewport.size,
            )

            self.window.blit(scaled, viewport.topleft)

        pygame.display.flip()

    def run(self):
        """Основной игровой цикл."""

        while self.running:
            dt = min(
                self.clock.tick(self.config["fps_limit"]) / 1000.0,
                cfg.MAX_DELTA_TIME,
            )

            self.handle_events()

            if not self.running:
                break

            self.update(dt)
            self.render()

        self.logger.info("Игровой цикл завершён.")
