"""Тесты фабрик-замыканий (ЛР 8)."""

import pytest

from src.timeseries import (
    create_date_range_filter,
    create_moving_average,
    create_pipeline,
    create_value_threshold_filter,
)

DATA = [
    {"date": "2026-12-01", "value": 20.5},
    {"date": "2026-12-02", "value": 22.0},
    {"date": "2026-12-03", "value": 19.8},
    {"date": "2026-12-04", "value": 21.3},
    {"date": "2026-12-05", "value": 23.1},
]


def test_date_range_filter_keeps_within_bounds():
    """Фильтр оставляет записи внутри диапазона и убирает вне его."""
    filtered = create_date_range_filter("2026-12-02", "2026-12-04")(DATA)
    assert [r["date"] for r in filtered] == ["2026-12-02", "2026-12-03", "2026-12-04"]


def test_date_range_filter_without_bounds_keeps_all():
    """Без границ фильтр возвращает все записи."""
    assert create_date_range_filter()(DATA) == DATA


def test_date_range_filter_only_start():
    """Можно задать только нижнюю границу."""
    filtered = create_date_range_filter(start="2026-12-04")(DATA)
    assert [r["date"] for r in filtered] == ["2026-12-04", "2026-12-05"]


def test_value_threshold_filter():
    """Фильтр убирает записи со значением ниже порога."""
    filtered = create_value_threshold_filter(21.0)(DATA)
    assert [r["value"] for r in filtered] == [22.0, 21.3, 23.1]


def test_moving_average_values():
    """Скользящее среднее считается по окну из последних точек."""
    smoothed = create_moving_average(3)(DATA)
    assert len(smoothed) == 3
    assert smoothed[0]["date"] == "2026-12-03"
    assert smoothed[0]["value"] == pytest.approx((20.5 + 22.0 + 19.8) / 3)
    assert smoothed[-1]["value"] == pytest.approx((19.8 + 21.3 + 23.1) / 3)


def test_moving_average_window_bigger_than_data():
    """Окно больше длины ряда — результат пустой список (граничный случай)."""
    assert create_moving_average(10)(DATA) == []


def test_moving_average_invalid_window():
    """Нулевое или отрицательное окно вызывают ValueError (граничный случай)."""
    with pytest.raises(ValueError):
        create_moving_average(0)(DATA)
    with pytest.raises(ValueError):
        create_moving_average(-2)(DATA)


def test_pipeline_applies_transforms_in_order():
    """Конвейер применяет трансформации последовательно."""
    pipeline = create_pipeline(
        [create_value_threshold_filter(20.0), create_moving_average(2)]
    )
    smoothed = pipeline(DATA)
    assert [r["date"] for r in smoothed] == ["2026-12-02", "2026-12-04", "2026-12-05"]


def test_pipeline_on_empty_input():
    """Пустой ввод не ломает конвейер (граничный случай)."""
    pipeline = create_pipeline([create_value_threshold_filter(0.0)])
    assert pipeline([]) == []
