"""Автоматические тесты пользовательских настроек."""

import json

from src.core.config_manager import (
    ConfigManager,
    DEFAULT_CONFIG,
)


def test_default_settings(tmp_path):
    """Первый запуск создаёт стандартные настройки."""

    manager = ConfigManager(tmp_path)

    result = manager.load()

    assert result == DEFAULT_CONFIG
    assert manager.path.exists()


def test_save_and_load(tmp_path):
    """Изменённые параметры сохраняются между запусками."""

    manager = ConfigManager(tmp_path)

    values = DEFAULT_CONFIG.copy()
    values["master_volume"] = 45
    values["fps_limit"] = 120
    values["show_fps"] = True

    assert manager.save(values) is True

    new_manager = ConfigManager(tmp_path)
    loaded = new_manager.load()

    assert loaded["master_volume"] == 45
    assert loaded["fps_limit"] == 120
    assert loaded["show_fps"] is True


def test_invalid_json(tmp_path):
    """Повреждённый JSON не приводит к аварийному завершению."""

    manager = ConfigManager(tmp_path)

    manager.path.write_text(
        "INVALID JSON DATA",
        encoding="utf-8",
    )

    loaded = manager.load()

    assert loaded == DEFAULT_CONFIG

    backup = tmp_path / "settings.json.bak"

    assert backup.exists()


def test_invalid_volume_high(tmp_path):
    """Громкость не превышает 100 процентов."""

    manager = ConfigManager(tmp_path)

    values = manager.validate({
        "master_volume": 500,
    })

    assert values["master_volume"] == 100


def test_invalid_volume_low(tmp_path):
    """Громкость не может быть отрицательной."""

    manager = ConfigManager(tmp_path)

    values = manager.validate({
        "master_volume": -150,
    })

    assert values["master_volume"] == 0


def test_invalid_fps(tmp_path):
    """Неподдерживаемое ограничение FPS заменяется стандартным."""

    manager = ConfigManager(tmp_path)

    values = manager.validate({
        "fps_limit": -60,
    })

    assert values["fps_limit"] == 60


def test_invalid_boolean(tmp_path):
    """Строка не должна приниматься за логическое значение."""

    manager = ConfigManager(tmp_path)

    values = manager.validate({
        "fullscreen": "yes",
        "show_fps": "true",
    })

    assert values["fullscreen"] is False
    assert values["show_fps"] is False


def test_missing_parameters(tmp_path):
    """Отсутствующие параметры заполняются стандартными значениями."""

    manager = ConfigManager(tmp_path)

    manager.path.write_text(
        json.dumps({"master_volume": 35}),
        encoding="utf-8",
    )

    loaded = manager.load()

    assert loaded["master_volume"] == 35
    assert loaded["fps_limit"] == 60
    assert loaded["background_animation"] is True


def test_reset_settings(tmp_path):
    """Сброс возвращает первоначальные параметры."""

    manager = ConfigManager(tmp_path)

    manager.save({
        "master_volume": 10,
        "fps_limit": 144,
    })

    assert manager.reset() == DEFAULT_CONFIG
