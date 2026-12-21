"""Управление звуковыми эффектами Void Protocol."""

import logging

import pygame

from src.core.settings import ASSETS_DIR


class AudioManager:
    """Загрузка и воспроизведение звуковых эффектов."""

    def __init__(self, volume=70):
        self.logger = logging.getLogger("void_protocol")

        self.enabled = bool(pygame.mixer.get_init())
        self.sounds = {}
        self.volume = 0.0

        self.set_volume(volume)

        if self.enabled:
            self.load_ui_sounds()

    def load_ui_sounds(self):
        names = (
            "hover",
            "confirm",
            "back",
            "volume",
        )

        for name in names:
            path = (
                ASSETS_DIR
                / "sounds"
                / "ui"
                / f"{name}.wav"
            )

            try:
                sound = pygame.mixer.Sound(str(path))
                sound.set_volume(self.volume)

                self.sounds[name] = sound

            except (OSError, pygame.error) as error:
                self.logger.warning(
                    "E002: Не удалось загрузить %s: %s",
                    name,
                    error,
                )

        self.logger.info(
            "Загружено звуков интерфейса: %s",
            len(self.sounds),
        )

    def set_volume(self, value):
        value = max(0, min(100, value))

        self.volume = value / 100.0

        for sound in self.sounds.values():
            sound.set_volume(self.volume)

        if self.enabled:
            pygame.mixer.music.set_volume(self.volume)

    def play(self, name):
        if not self.enabled or self.volume <= 0:
            return

        sound = self.sounds.get(name)

        if sound is not None:
            sound.play()
