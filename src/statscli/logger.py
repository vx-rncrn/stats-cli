"""Вывод событий в консоль и файл."""

import logging


def setup_logging(path, verbose=False):
    """Настраивает один набор обработчиков на запуск."""
    logger = logging.getLogger("statscli")
    logger.propagate = False
    logger.setLevel(logging.DEBUG)
    for old in logger.handlers[:]:
        logger.removeHandler(old)
        old.close()
    path.parent.mkdir(parents=True, exist_ok=True)
    file = logging.FileHandler(path, mode="a", encoding="utf-8")
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    for handler in (console, file):
        handler.setFormatter(
            logging.Formatter(
                "[%(asctime)s] [%(levelname)s] %(message)s",
                "%Y-%m-%d %H:%M:%S",
            )
        )
        logger.addHandler(handler)
    return logger
