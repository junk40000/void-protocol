"""Состояния игрового приложения."""

from enum import Enum, auto


class GameState(Enum):
    """Возможные состояния игры."""

    LOADING = auto()
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    SETTINGS = auto()
    STATISTICS = auto()
    UPGRADES = auto()
    LEVEL_UP = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    EXIT = auto()
