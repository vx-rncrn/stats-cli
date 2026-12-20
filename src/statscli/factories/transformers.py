"""Фильтры и преобразования числовых рядов."""

import logging

log = logging.getLogger(__name__)


def create_min_filter(limit):
    """Оставляет значения от limit включительно."""

    def minimum(values):
        return [x for x in values if x >= limit]

    return minimum


def create_max_filter(limit):
    """Оставляет значения до limit включительно."""

    def maximum(values):
        return [x for x in values if x <= limit]

    return maximum


def create_scale(factor):
    """Умножает элементы на коэффициент."""

    def scale(values):
        return [x * factor for x in values]

    return scale


def create_pipeline(steps):
    """Фиксирует порядок шагов в замыкании."""
    operations = tuple(steps)

    def process(values):
        for step in operations:
            values = step(values)
            log.debug("%s: осталось %d", step.__name__, len(values))
        return values

    return process
