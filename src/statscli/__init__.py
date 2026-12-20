"""Калькулятор статистики."""

from .analyzers import Dataset
from .decorators import count_calls, log_calls, measure_time
from .factories import (
    create_normalizer,
    create_outlier_filter,
    create_pipeline,
    create_range_filter,
)
from .pipeline import Pipeline

__version__ = "1.1.0"
__all__ = [
    "Dataset",
    "Pipeline",
    "count_calls",
    "create_normalizer",
    "create_outlier_filter",
    "create_pipeline",
    "create_range_filter",
    "log_calls",
    "measure_time",
]
