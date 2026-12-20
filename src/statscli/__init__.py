"""Калькулятор статистики."""

from .analyzers import Sample
from .decorators import log_calls, count_calls, measure_time
from .factories import (
    create_min_filter,
    create_max_filter,
    create_scale,
    create_pipeline,
)
from .pipeline import Pipeline

__version__ = "1.0.0"
__all__ = [
    "Sample",
    "log_calls",
    "count_calls",
    "measure_time",
    "create_min_filter",
    "create_max_filter",
    "create_scale",
    "create_pipeline",
    "Pipeline",
]
