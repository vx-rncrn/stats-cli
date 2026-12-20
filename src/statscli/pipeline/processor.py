"""Последовательное выполнение операций."""

from ..decorators import log_calls, measure_time
from ..factories import create_pipeline


class Pipeline:
    """Конвейер с доступом к отдельным шагам."""

    def __init__(self, steps):
        self._steps = tuple(steps)
        self._run = create_pipeline(self._steps)

    def __iter__(self):
        return iter(self._steps)

    def __len__(self):
        return len(self._steps)

    @log_calls
    @measure_time
    def process(self, values):
        """Применяет шаги к копии входных данных."""
        return self._run(list(values))
