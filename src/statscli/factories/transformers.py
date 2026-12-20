"""Фильтрация и нормализация чисел."""

import logging
import math
from statistics import mean, pstdev

log = logging.getLogger(__name__)


def create_outlier_filter(threshold):
    """Исключает значения, модуль которых превышает порог."""
    if threshold < 0 or not math.isfinite(threshold):
        raise ValueError("Порог должен быть конечным и неотрицательным")

    def outliers(values):
        return [x for x in values if abs(x) <= threshold]

    return outliers


def create_range_filter(min_v, max_v):
    """Оставляет числа в замкнутом диапазоне. None снимает границу."""
    for bound in (min_v, max_v):
        if bound is not None and not math.isfinite(bound):
            raise ValueError("Границы должны быть конечными")
    if min_v is not None and max_v is not None and min_v > max_v:
        raise ValueError("Нижняя граница выше верхней")

    def in_range(values):
        return [
            x
            for x in values
            if (min_v is None or x >= min_v) and (max_v is None or x <= max_v)
        ]

    return in_range


def create_normalizer(method):
    """Приводит ряд к [0, 1] или к стандартным оценкам."""
    if method not in ("minmax", "zscore"):
        raise ValueError("Методы нормализации: minmax, zscore")

    def normalize(values):
        if not values:
            return []
        if method == "minmax":
            offset = min(values)
            divisor = max(values) - offset
        else:
            offset = mean(values)
            divisor = pstdev(values)
        if not math.isfinite(divisor):
            raise ValueError("Слишком большой диапазон для нормализации")
        if divisor == 0:
            return [0.0] * len(values)
        return [(x - offset) / divisor for x in values]

    return normalize


def create_pipeline(transforms):
    """Фиксирует порядок шагов в замыкании."""
    operations = tuple(transforms)

    def process(values):
        for step in operations:
            values = step(values)
            log.debug("%s: осталось %d", step.__name__, len(values))
        return values

    return process
