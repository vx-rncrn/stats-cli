"""Загрузка и анализ чисел."""

import json
import math
from pathlib import Path
from statistics import median, pstdev

from ..decorators import count_calls


class Sample:
    """Набор конечных чисел с историей преобразований."""

    def __init__(self, values, history=()):
        numbers = []
        for x in values:
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                raise ValueError("Ожидались числа")
            if not math.isfinite(x):
                raise ValueError("Числа должны быть конечными")
            numbers.append(float(x))
        self._values = tuple(numbers)
        self._history = tuple(history)

    @classmethod
    def from_text(cls, text: str):
        """Разбирает числа, разделённые пробелами или переносами."""
        return cls(map(float, text.split()))

    @classmethod
    def from_json(cls, text: str):
        """Разбирает массив чисел JSON."""
        values = json.loads(text) if text.strip() else []
        if not isinstance(values, list):
            raise ValueError("Нужен массив JSON")
        return cls(values)

    @classmethod
    def from_file(cls, path: Path):
        """Выбирает формат по расширению."""
        text = path.read_text(encoding="utf-8-sig")
        if path.suffix.lower() == ".json":
            return cls.from_json(text)
        if path.suffix.lower() == ".txt":
            return cls.from_text(text)
        raise ValueError("Нужен файл .txt или .json")

    def __len__(self):
        return len(self._values)

    def __iter__(self):
        return iter(self._values)

    def __str__(self):
        return f"Чисел: {len(self)}"

    def __call__(self, pipeline):
        names = tuple(step.__name__ for step in pipeline)
        return type(self)(pipeline.process(self), self._history + names)

    def history(self):
        """Возвращает последовательность применённых операций."""
        return self._history

    @count_calls
    def result(self, mode: str):
        """Возвращает числа, сводку или показатели разброса."""
        if mode == "process":
            return list(self)
        if mode == "stats":
            return dict(
                count=len(self),
                minimum=min(self, default=None),
                maximum=max(self, default=None),
                mean=math.fsum(self) / len(self) if self else None,
            )
        if mode == "analyze":
            return dict(
                median=median(self) if self else None,
                stddev=pstdev(self) if self else None,
            )
        raise ValueError("Неизвестный режим")
