"""Командная строка калькулятора."""

import argparse
import json
import logging
import sys
from pathlib import Path

from . import (
    Dataset,
    Pipeline,
    __version__,
    create_normalizer,
    create_outlier_filter,
    create_range_filter,
)
from .logger import setup_logging


def parse_args(argv):
    """Разбирает параметры запуска."""
    parser = argparse.ArgumentParser(
        description="Калькулятор статистики", allow_abbrev=False
    )
    parser.add_argument(
        "-i", "--input", type=Path, required=True, help="TXT или JSON"
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="файл JSON, по умолчанию вывод на экран",
    )
    parser.add_argument(
        "-m",
        "--mode",
        required=True,
        choices=["process", "stats", "analyze"],
        help="числа, статистика или полный анализ",
    )
    parser.add_argument(
        "--min-value", "--min", type=float, help="нижняя граница включительно"
    )
    parser.add_argument(
        "--max-value", "--max", type=float, help="верхняя граница включительно"
    )
    parser.add_argument(
        "--outlier-threshold", type=float, help="максимальный модуль числа"
    )
    parser.add_argument(
        "--normalize",
        choices=["minmax", "zscore"],
        help="нормализация после фильтров",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="подробный вывод"
    )
    return parser.parse_args(argv)


def build_pipeline(args):
    """Сначала удаляет выбросы, затем отбирает и нормализует числа."""
    steps = []
    if args.outlier_threshold is not None:
        steps.append(create_outlier_filter(args.outlier_threshold))
    if args.min_value is not None or args.max_value is not None:
        steps.append(create_range_filter(args.min_value, args.max_value))
    if args.normalize:
        steps.append(create_normalizer(args.normalize))
    return Pipeline(steps)


def same_path(a, b):
    """Учитывает совпадающие пути, символические и жёсткие ссылки."""
    return a.resolve() == b.resolve() or (
        a.exists() and b.exists() and a.samefile(b)
    )


def main(argv=None):
    """Запускает обработку и возвращает код завершения."""
    args = parse_args(argv)
    path = Path("data/app.log")
    try:
        if same_path(args.input, path) or (
            args.output
            and (
                same_path(args.input, args.output)
                or same_path(path, args.output)
            )
        ):
            logging.error("Вход, выход и журнал должны различаться")
            return 2
        log = setup_logging(path, args.verbose)
    except (OSError, RuntimeError) as exc:
        logging.error("Ошибка пути или журнала: %s", exc)
        return 2
    log.info("Калькулятор %s, режим %s", __version__, args.mode)
    log.debug("Параметры: %s", vars(args))
    try:
        sample = Dataset.from_file(args.input)
        log.info("Загружено чисел: %d", len(sample))
        pipeline = build_pipeline(args)
        filtered = sample(pipeline) if pipeline else sample
        if not filtered:
            log.warning("Нет чисел для расчёта")
        text = json.dumps(filtered.result(args.mode), allow_nan=False)
    except OSError as exc:
        log.error("Ошибка чтения: %s", exc)
        return 1
    except (ValueError, OverflowError, RecursionError) as exc:
        log.error("Ошибка данных: %s", exc)
        return 3
    try:
        if args.output is None:
            sys.stdout.write(text + "\n")
        else:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text + "\n", encoding="utf-8")
    except OSError as exc:
        log.error("Ошибка записи: %s", exc)
        return 2
    log.info("Готово. Результат: %s", args.output or "консоль")
    return 0
