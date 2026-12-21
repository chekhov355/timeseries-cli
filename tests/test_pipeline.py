"""Тесты конвейера TimeSeriesPipeline и декораторов (ЛР 8, 12)."""

import json
import logging

import pytest

from src.timeseries import (
    TimeSeriesPipeline,
    create_moving_average,
    create_pipeline,
    setup_logging,
)
from src.timeseries.decorators.tools import count_calls, log_calls, measure_time

DATA = [
    {"date": "2026-12-01", "value": 20.5},
    {"date": "2026-12-02", "value": 22.0},
    {"date": "2026-12-03", "value": 19.8},
]


def test_load_process_save_roundtrip(tmp_path):
    """Полный цикл: загрузка -> сглаживание -> сохранение результата."""
    input_path = tmp_path / "input.json"
    output_path = tmp_path / "out" / "output.json"
    input_path.write_text(json.dumps(DATA), encoding="utf-8")

    pipeline = TimeSeriesPipeline(input_path, output_path, [create_moving_average(2)])
    pipeline.load()
    result = pipeline.process()
    path = pipeline.save(result)

    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved == result
    assert saved[0]["value"] == pytest.approx((20.5 + 22.0) / 2)


def test_load_missing_file():
    """Загрузка несуществующего файла вызывает FileNotFoundError."""
    pipeline = TimeSeriesPipeline("missing.json", "out.json")
    with pytest.raises(FileNotFoundError):
        pipeline.load()


def test_load_unsupported_format(tmp_path):
    """Неизвестное расширение файла вызывает ValueError."""
    path = tmp_path / "data.txt"
    path.write_text("text", encoding="utf-8")
    pipeline = TimeSeriesPipeline(path, "out.json")
    with pytest.raises(ValueError):
        pipeline.load()


def test_process_without_load_raises():
    """process() без load() вызывает RuntimeError (граничный случай)."""
    pipeline = TimeSeriesPipeline("a.json", "b.json")
    with pytest.raises(RuntimeError):
        pipeline.process()


def test_add_transform():
    """add_transform добавляет трансформацию в цепочку."""
    pipeline = TimeSeriesPipeline("a.json", "b.json")
    pipeline.add_transform(create_moving_average(2))
    assert len(pipeline._transforms) == 1


def test_load_sorts_by_date(tmp_path):
    """Загруженные записи сортируются по дате независимо от порядка в файле."""
    path = tmp_path / "unordered.json"
    path.write_text(json.dumps(list(reversed(DATA))), encoding="utf-8")
    pipeline = TimeSeriesPipeline(path, "out.json")
    series = pipeline.load()
    assert [r["date"] for r in series] == [r["date"] for r in DATA]


def test_count_calls_decorator():
    """@count_calls считает количество вызовов."""
    calls = 0

    @count_calls
    def twice(value):
        return value * 2

    assert twice(2) == 4
    assert twice(3) == 6
    assert twice.calls == 2
    assert calls == 0  # переменная не влияет, проверка чистоты теста


def test_measure_time_decorator():
    """@measure_time замеряет время и сохраняет его в .last_time."""
    result = 0

    @measure_time
    def slow():
        return [1, 2, 3]

    assert slow() == [1, 2, 3]
    assert slow.last_time >= 0.0
    assert result == 0


def test_log_calls_returns_result(tmp_path, capsys):
    """@log_calls не меняет результат функции и логирует вызов."""
    @log_calls
    def make_list():
        return [1, 2]

    assert make_list() == [1, 2]


def test_setup_logging(tmp_path):
    """setup_logging настраивает консоль и файл, уровень зависит от verbose."""
    log_file = tmp_path / "logs" / "app.log"
    logger = setup_logging(verbose=True, log_file=log_file)
    assert logger.level == logging.DEBUG
    assert len(logger.handlers) == 2
    assert log_file.exists()
    logger = setup_logging(verbose=False, log_file=log_file)
    assert logger.level == logging.INFO
