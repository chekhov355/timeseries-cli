"""Декораторы утилиты (ЛР 8 + новый декоратор из проекта).

Содержит:
    @log_calls     — логирует каждый вызов функции (уровень DEBUG);
    @count_calls   — считает число вызовов в атрибуте .calls;
    @measure_time  — замеряет время выполнения (новый декоратор проекта).
"""

import functools
import logging
import time
from typing import Any, Callable

logger = logging.getLogger("timeseries.decorators")


def log_calls(func: Callable) -> Callable:
    """Логирует каждый вызов декорируемой функции на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов %s(args=%r, kwargs=%r)", func.__name__, args, kwargs)
        try:
            result = func(*args, **kwargs)
        except Exception as exc:
            logger.error("%s завершилась ошибкой: %s", func.__name__, exc)
            raise
        if hasattr(result, "__len__"):
            logger.debug("%s вернула %d элементов", func.__name__, len(result))
        else:
            logger.debug("%s завершилась", func.__name__)
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает количество вызовов функции; счётчик — атрибут wrapper.calls."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1
        logger.debug("%s: вызов номер %d", func.__name__, wrapper.calls)
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            logger.error("%s завершилась ошибкой: %s", func.__name__, exc)
            raise

    wrapper.calls = 0
    return wrapper


def measure_time(func: Callable) -> Callable:
    """Замеряет время выполнения функции (новый декоратор проекта).

    Время последнего вызова доступно как wrapper.last_time (в секундах).
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs: Any) -> Any:
        started = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        except Exception as exc:
            elapsed = time.perf_counter() - started
            logger.error("%s завершилась ошибкой за %.6f с: %s", func.__name__, elapsed, exc)
            raise
        wrapper.last_time = time.perf_counter() - started
        logger.info("%s выполнена за %.6f с", func.__name__, wrapper.last_time)
        return result

    wrapper.last_time = 0.0
    return wrapper
