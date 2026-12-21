"""Основные настройки Void Protocol."""

from pathlib import Path


# Пути проекта
ROOT_DIR = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT_DIR / "assets"
DATA_DIR = ROOT_DIR / "data"


# Параметры приложения
GAME_TITLE = "VOID PROTOCOL"
GAME_SUBTITLE = "ПРОТОКОЛ «БЕЗДНА»"

WIDTH = 1280
HEIGHT = 720
RESOLUTION = (WIDTH, HEIGHT)

FPS = 60
MAX_DELTA_TIME = 0.05


# Основные цвета
BACKGROUND = (5, 9, 18)
PANEL = (12, 23, 37)
PANEL_LIGHT = (20, 38, 55)

WHITE = (226, 237, 248)
GRAY = (115, 140, 163)
DARK_GRAY = (47, 66, 84)

CYAN = (47, 224, 245)
CYAN_DARK = (17, 106, 137)

RED = (255, 71, 96)
GREEN = (77, 225, 165)
ORANGE = (255, 165, 70)
PURPLE = (164, 100, 255)


# Системные шрифты с поддержкой кириллицы
FONT_NAMES = (
    "dejavusans",
    "liberationsans",
    "arial",
)

MONO_FONT_NAMES = (
    "dejavusansmono",
    "liberationmono",
)
