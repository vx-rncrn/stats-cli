"""Сравнение вычислений в памяти без чтения и записи файлов."""

import cProfile
import pstats
import sys
from pathlib import Path
from timeit import repeat


def measure(label, func):
    """Показывает лучшее среднее время из трёх серий."""
    seconds = min(repeat(func, number=5, repeat=3)) / 5
    print(f"{label:18} {seconds * 1000:.4f} мс")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
    from statscli import (
        Dataset,
        Pipeline,
        create_normalizer,
        create_outlier_filter,
    )

    data = Dataset(range(10000))
    empty = Pipeline([])
    limit = create_outlier_filter(5000)
    scale = create_normalizer("minmax")
    profiler = cProfile.Profile()
    profiler.runcall(data.result, "analyze")
    pstats.Stats(profiler).strip_dirs().sort_stats("cumulative").print_stats(5)
    measure("outliers", lambda: limit(data))
    measure("minmax", lambda: scale(data))
    for mode in ("process", "stats", "analyze"):
        measure(mode, lambda mode=mode: data.result(mode))
    assert data(empty).result("stats") == data.result("stats")
    measure("stats до", lambda: data(empty).result("stats"))
    measure("stats после", lambda: data.result("stats"))
