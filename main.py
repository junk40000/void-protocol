"""Точка входа в игру Void Protocol."""

import sys

from src.utils.logger import setup_logging


def main() -> int:
    """Запускает приложение и обрабатывает ошибки."""

    logger = setup_logging()

    logger.info("Запуск Void Protocol.")

    try:
        import pygame

    except ImportError:
        logger.error(
            "E012: Библиотека pygame-ce не установлена. "
            "Выполните: python -m pip install -r requirements.txt"
        )
        return 1

    try:
        from src.core.game import Game

        game = Game()
        game.run()

        return 0

    except pygame.error as error:
        logger.exception(
            "E011: Ошибка графической подсистемы: %s",
            error,
        )
        return 1

    except KeyboardInterrupt:
        logger.info("Программа остановлена пользователем.")
        return 0

    except Exception:
        logger.exception(
            "E999: Непредвиденная ошибка приложения."
        )
        return 1

    finally:
        pygame.quit()
        logger.info("Завершение Void Protocol.")


if __name__ == "__main__":
    sys.exit(main())
