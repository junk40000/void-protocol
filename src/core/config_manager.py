"""Загрузка, проверка и сохранение настроек Void Protocol."""

import json
import logging
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


DEFAULT_CONFIG = {
    "fullscreen": False,
    "fps_limit": 60,
    "show_fps": False,
    "background_animation": True,
    "master_volume": 70,
}

FPS_OPTIONS = (30, 60, 90, 120, 144)


class ConfigManager:
    """Управляет пользовательскими настройками игры."""

    def __init__(self, config_dir=None):
        self.logger = logging.getLogger("void_protocol")

        if config_dir is None:
            base_dir = Path(
                os.environ.get(
                    "XDG_CONFIG_HOME",
                    Path.home() / ".config",
                )
            )

            config_dir = base_dir / "void-protocol"

        self.directory = Path(config_dir)
        self.path = self.directory / "settings.json"

        self.data = DEFAULT_CONFIG.copy()

    def validate(self, data):
        """Проверяет типы и допустимые значения параметров."""

        if not isinstance(data, dict):
            raise ValueError(
                "Настройки должны быть объектом JSON."
            )

        result = DEFAULT_CONFIG.copy()

        boolean_keys = (
            "fullscreen",
            "show_fps",
            "background_animation",
        )

        for key in boolean_keys:
            value = data.get(key, DEFAULT_CONFIG[key])

            if type(value) is bool:
                result[key] = value
            else:
                self.logger.warning(
                    "E004: Некорректное значение %s.",
                    key,
                )

        fps = data.get("fps_limit", 60)

        if type(fps) is int and fps in FPS_OPTIONS:
            result["fps_limit"] = fps
        else:
            self.logger.warning(
                "E004: Некорректное ограничение FPS."
            )

        volume = data.get("master_volume", 70)

        if type(volume) is int:
            result["master_volume"] = max(
                0, min(100, volume)
            )
        else:
            self.logger.warning(
                "E004: Некорректное значение громкости."
            )

        return result

    def load(self):
        """Загружает настройки из JSON."""

        try:
            with self.path.open(
                "r",
                encoding="utf-8",
            ) as file:
                raw_data = json.load(file)

            self.data = self.validate(raw_data)

            self.logger.info(
                "Настройки успешно загружены."
            )

        except FileNotFoundError:
            self.logger.info(
                "Первый запуск. Создание настроек."
            )

            self.data = DEFAULT_CONFIG.copy()
            self.save()

        except (ValueError, UnicodeError) as error:
            self.logger.warning(
                "E004: Повреждён файл настроек: %s",
                error,
            )

            self.data = DEFAULT_CONFIG.copy()

            try:
                backup = self.path.with_suffix(".json.bak")
                self.path.replace(backup)

                self.logger.info(
                    "Создана резервная копия: %s",
                    backup,
                )

                self.save()

            except OSError as backup_error:
                self.logger.warning(
                    "E005: Ошибка резервного копирования: %s",
                    backup_error,
                )

        except OSError as error:
            self.logger.warning(
                "E005: Ошибка чтения настроек: %s",
                error,
            )

            self.data = DEFAULT_CONFIG.copy()

        return self.data.copy()

    def save(self, data=None):
        """Безопасно сохраняет настройки через временный файл."""

        temporary_path = None

        try:
            if data is not None:
                validated = self.validate(data)
            else:
                validated = self.validate(self.data)

            self.directory.mkdir(
                parents=True,
                exist_ok=True,
            )

            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.directory,
                prefix="settings-",
                suffix=".tmp",
                delete=False,
            ) as file:
                temporary_path = Path(file.name)

                json.dump(
                    validated,
                    file,
                    ensure_ascii=False,
                    indent=4,
                )

                file.write("\n")

            temporary_path.replace(self.path)

            self.data = validated.copy()

            self.logger.info(
                "Настройки сохранены: %s",
                self.path,
            )

            return True

        except (OSError, ValueError) as error:
            self.logger.error(
                "E010: Не удалось сохранить настройки: %s",
                error,
            )

            return False

        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass

    def reset(self):
        """Возвращает стандартные настройки."""

        return DEFAULT_CONFIG.copy()
