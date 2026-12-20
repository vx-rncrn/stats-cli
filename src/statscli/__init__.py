"""Калькулятор статистики."""

from .analyzers import Sample
from .decorators import count_calls, log_calls, measure_time
from .factories import (
    create_max_filter,
    create_min_filter,
    create_pipeline,
    create_scale,
)
from .pipeline import Pipeline

__version__ = "1.0.0"
__all__ = [
    "Pipeline",
    "Sample",
    "count_calls",
    "create_max_filter",
    "create_min_filter",
    "create_pipeline",
    "create_scale",
    "log_calls",
    "measure_time",
]
