"""Настройка логирования для утилиты обработки временных рядов (ЛР 11).

Логи пишутся одновременно в консоль и в файл data/app.log (режим "a").
"""

import logging
from pathlib import Path
from typing import Union

_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logging(
    verbose: bool = False, log_file: Union[str, Path] = "data/app.log"
) -> logging.Logger:
    """Настраивает и возвращает логгер "timeseries".

    Args:
        verbose: если True — уровень DEBUG (подробный вывод), иначе INFO.
        log_file: путь к файлу журнала; файл дописывается, а не перезаписывается.

    Returns:
        Настроенный логгер с двумя обработчиками: консоль и файл.
    """
    level = logging.DEBUG if verbose else logging.INFO
    logger = logging.getLogger("timeseries")
    logger.setLevel(level)
    logger.handlers.clear()

    formatter = logging.Formatter(_FORMAT)

    console = logging.StreamHandler()
    console.setLevel(level)
    console.setFormatter(formatter)
    logger.addHandler(console)

    path = Path(log_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(path, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    logger.debug("Логирование настроено: verbose=%s, файл=%s", verbose, path)
    return logger
