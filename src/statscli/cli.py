"""Командная строка калькулятора."""

import argparse
import json
import logging
import math
from pathlib import Path

from . import (
    Pipeline,
    Sample,
    __version__,
    create_max_filter,
    create_min_filter,
    create_scale,
)
from .logger import setup_logging


def parse_args(argv):
    """Разбирает параметры запуска."""
    parser = argparse.ArgumentParser(description="Калькулятор статистики")
    parser.add_argument(
        "-i", "--input", type=Path, required=True, help="TXT или JSON"
    )
    parser.add_argument(
        "-o", "--output", type=Path, required=True, help="результат JSON"
    )
    parser.add_argument(
        "-m",
        "--mode",
        required=True,
        choices=["process", "stats", "analyze"],
        help="числа, сводка или разброс",
    )
    parser.add_argument(
        "--min", type=float, help="нижняя граница включительно"
    )
    parser.add_argument(
        "--max", type=float, help="верхняя граница включительно"
    )
    parser.add_argument("--scale", type=float, help="множитель после отбора")
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="подробный вывод"
    )
    return parser.parse_args(argv)


def build_pipeline(args):
    """Сначала отбирает числа, затем изменяет масштаб."""
    if args.min is not None and args.max is not None and args.min > args.max:
        raise ValueError("Нижняя граница выше верхней")
    steps = []
    for value, factory in [
        (args.min, create_min_filter),
        (args.max, create_max_filter),
        (args.scale, create_scale),
    ]:
        if value is not None:
            if not math.isfinite(value):
                raise ValueError("Параметр должен быть конечным")
            steps.append(factory(value))
    return Pipeline(steps)


def main(argv=None):
    """Запускает обработку и возвращает код завершения."""
    args = parse_args(argv)
    path = Path("data/app.log")
    if args.input.resolve() == args.output.resolve() or path.resolve() in (
        args.input.resolve(),
        args.output.resolve(),
    ):
        logging.error("Вход, выход и журнал должны различаться")
        return 2
    try:
        log = setup_logging(path, args.verbose)
    except OSError as exc:
        logging.error("Ошибка журнала: %s", exc)
        return 2
    log.info("Калькулятор %s, режим %s", __version__, args.mode)
    log.debug("Параметры: %s", vars(args))
    try:
        sample = Sample.from_file(args.input)
        log.info("Загружено чисел: %d", len(sample))
        pipeline = build_pipeline(args)
        filtered = sample(pipeline) if pipeline else sample
        if not filtered:
            log.warning("Нет чисел для расчёта")
        result = filtered.result(args.mode)
        text = json.dumps(result, allow_nan=False)
    except OSError as exc:
        log.error("Ошибка чтения: %s", exc)
        return 1
    except (ValueError, OverflowError) as exc:
        log.error("Ошибка данных: %s", exc)
        return 3
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    except OSError as exc:
        log.error("Ошибка записи: %s", exc)
        return 2
    log.info("Результат сохранён в %s", args.output)
    return 0
