"""Настройка журналирования игровых событий."""

import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging() -> logging.Logger:
    """Создаёт консольный и файловый журналы."""

    logger = logging.getLogger("void_protocol")
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    state_dir = Path(
        os.environ.get(
            "XDG_STATE_HOME",
            Path.home() / ".local" / "state",
        )
    )

    log_dir = state_dir / "void-protocol"

    try:
        log_dir.mkdir(parents=True, exist_ok=True)

        file_handler = RotatingFileHandler(
            log_dir / "game.log",
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )

        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    except OSError as error:
        logger.warning(
            "E005: Не удалось создать файл журнала: %s",
            error,
        )

    return logger
