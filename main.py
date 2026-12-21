#!/usr/bin/env python3
"""CLI-утилита обработки временных рядов (итоговый проект, вариант 8).

Режимы работы:
    process — фильтрация (даты, порог) и сглаживание, сохранение результата;
    analyze — фильтр по порогу, тренд и среднее по месяцам;
    stats   — сводная статистика ряда и скользящее среднее.

Коды выхода: 0 — успех, 1 — непредвиденная ошибка,
2 — файл не найден, 3 — некорректный формат данных.
"""

import argparse
import json
import sys
from pathlib import Path

# Делаем пакет доступным при запуске из корня проекта
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from timeseries import (  # noqa: E402
    TimeSeriesPipeline,
    create_date_range_filter,
    create_moving_average,
    create_pipeline,
    create_value_threshold_filter,
    setup_logging,
)

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_NO_FILE = 2
EXIT_BAD_FORMAT = 3


def build_parser() -> argparse.ArgumentParser:
    """Собирает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="timeseries-cli",
        description="Обработка временных рядов: фильтрация, сглаживание, статистика.",
    )
    parser.add_argument(
        "-i", "--input", required=True,
        help="путь к входному файлу (.json или .csv)",
    )
    parser.add_argument(
        "-o", "--output", default="data/output.json",
        help="путь к выходному JSON-файлу (по умолчанию data/output.json)",
    )
    parser.add_argument(
        "-m", "--mode", required=True, choices=["process", "analyze", "stats"],
        help="режим работы утилиты",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="подробный вывод (уровень логирования DEBUG)",
    )
    parser.add_argument(
        "--start-date", default=None,
        help="начало диапазона дат (YYYY-MM-DD, включительно)",
    )
    parser.add_argument(
        "--end-date", default=None,
        help="конец диапазона дат (YYYY-MM-DD, включительно)",
    )
    parser.add_argument(
        "--min-value", type=float, default=None,
        help="порог: оставить записи со значением не меньше заданного",
    )
    parser.add_argument(
        "--window", type=int, default=None,
        help="размер окна скользящего среднего",
    )
    parser.add_argument(
        "--log-file", default="data/app.log",
        help="путь к файлу журнала (по умолчанию data/app.log)",
    )
    return parser


def build_transforms(args: argparse.Namespace) -> list:
    """Собирает цепочку фабрик-трансформаций по аргументам CLI."""
    transforms = []
    if args.start_date or args.end_date:
        transforms.append(create_date_range_filter(args.start_date, args.end_date))
    if args.min_value is not None:
        transforms.append(create_value_threshold_filter(args.min_value))
    if args.window is not None:
        transforms.append(create_moving_average(args.window))
    return transforms


def run(argv=None) -> int:
    """Точка входа CLI; возвращает код выхода."""
    args = build_parser().parse_args(argv)
    logger = setup_logging(verbose=args.verbose, log_file=args.log_file)
    logger.info("Запуск: режим=%s, вход=%s", args.mode, args.input)

    pipeline = TimeSeriesPipeline(args.input, args.output, build_transforms(args))
    try:
        pipeline.load()
    except FileNotFoundError:
        logger.error("Файл не найден: %s", args.input)
        print(f"Ошибка: файл не найден: {args.input}", file=sys.stderr)
        return EXIT_NO_FILE
    except (json.JSONDecodeError, ValueError) as exc:
        logger.error("Ошибка формата: %s", exc)
        print(f"Ошибка: некорректный формат данных: {exc}")
        return EXIT_BAD_FORMAT

    try:
        if args.mode == "process":
            result = pipeline.process()
            path = pipeline.save(result)
            print(f"Обработано {len(result)} записей, результат сохранён: {path}")
        elif args.mode == "analyze":
            series = pipeline.series
            records = sorted(series, key=lambda r: r["date"])
            if args.min_value is not None:
                records = create_value_threshold_filter(args.min_value)(records)
            print(f"Записей после фильтра: {len(records)}")
            print(f"Тренд: {series.trend()}")
            print("Среднее по месяцам:")
            for month, value in series.group_by_month().items():
                print(f"  {month}: {value:.2f}")
        else:  # mode == "stats"
            series = pipeline.series
            print(f"Записей: {len(series)}")
            print(f"Среднее: {series.mean():.2f}")
            print(f"Максимум: {series.max_value():.2f}")
            print(f"Минимум: {series.min_value():.2f}")
            print(f"Тренд: {series.trend()}")
            if args.window:
                smoothed = create_moving_average(args.window)(
                    sorted(series, key=lambda r: r["date"])
                )
                print(f"Скользящее среднее (окно={args.window}): {len(smoothed)} точек")
                for point in smoothed:
                    print(f"  {point['date']}: {point['value']:.2f}")
        logger.info("Завершено успешно")
        return EXIT_OK
    except (json.JSONDecodeError, ValueError) as exc:
        logger.error("Ошибка данных: %s", exc)
        print(f"Ошибка: {exc}")
        return EXIT_BAD_FORMAT
    except Exception as exc:  # noqa: BLE001 — страховка для кода выхода 1
        logger.error("Непредвиденная ошибка: %s", exc)
        print(f"Ошибка: {exc}")
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(run())
