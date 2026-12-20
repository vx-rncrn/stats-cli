"""Декораторы операций с числами."""

import logging
from functools import wraps
from time import perf_counter

log = logging.getLogger(__name__)


def log_calls(func):
    """Показывает вызовы в подробном режиме."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        log.debug("Вызов %s", func.__name__)
        return func(*args, **kwargs)

    return wrapper


def count_calls(func):
    """Хранит число вызовов в атрибуте calls."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)

    wrapper.calls = 0
    return wrapper


def measure_time(func):
    """Записывает время выполнения в журнал."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        result = func(*args, **kwargs)
        log.debug("%s: %.6f с", func.__name__, perf_counter() - start)
        return result

    return wrapper
