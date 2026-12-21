"""Тесты класса-анализатора TimeSeries (ЛР 7, 9)."""

import json

import pytest

from src.timeseries import TimeSeries

DATA = [
    {"date": "2026-11-30", "value": 16.1},
    {"date": "2026-12-01", "value": 20.5},
    {"date": "2026-12-02", "value": 22.0},
    {"date": "2026-12-03", "value": 19.8},
]


def test_from_json(tmp_path):
    """Загрузка из корректного JSON-файла."""
    path = tmp_path / "series.json"
    path.write_text(json.dumps(DATA), encoding="utf-8")
    series = TimeSeries.from_json(path)
    assert len(series) == 4
    assert series[1]["value"] == 20.5


def test_from_csv(tmp_path):
    """Загрузка из корректного CSV-файла с заголовком date,value."""
    path = tmp_path / "series.csv"
    path.write_text("date,value\n2026-01-01,5\n2026-01-02,7\n", encoding="utf-8")
    series = TimeSeries.from_csv(path)
    assert len(series) == 2
    assert series[0] == {"date": "2026-01-01", "value": 5.0}


def test_from_json_missing_file():
    """Несуществующий файл вызывает FileNotFoundError (граничный случай)."""
    with pytest.raises(FileNotFoundError):
        TimeSeries.from_json("no_such_file.json")


def test_from_json_not_a_list(tmp_path):
    """JSON не со списком записей вызывает ValueError (граничный случай)."""
    path = tmp_path / "bad.json"
    path.write_text('{"date": "2026-12-01"}', encoding="utf-8")
    with pytest.raises(ValueError):
        TimeSeries.from_json(path)


def test_from_json_broken_json(tmp_path):
    """Некорректный JSON вызывает json.JSONDecodeError (граничный случай)."""
    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        TimeSeries.from_json(path)


def test_from_csv_bad_header(tmp_path):
    """CSV без колонок date/value вызывает ValueError (граничный случай)."""
    path = tmp_path / "bad.csv"
    path.write_text("x,y\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        TimeSeries.from_csv(path)


def test_magic_methods():
    """__len__, __iter__, __getitem__, __str__, __call__ работают."""
    series = TimeSeries(DATA)
    assert len(series) == 4
    assert [r["date"] for r in series] == [r["date"] for r in DATA]
    assert series[2]["value"] == 22.0
    assert str(series).startswith("TimeSeries(4 записей")
    assert series() == [16.1, 20.5, 22.0, 19.8]
    assert series(0) == DATA[0]


def test_str_on_empty():
    """Пустой ряд печатается без ошибки (граничный случай)."""
    assert str(TimeSeries([])) == "TimeSeries(0 записей)"


def test_statistics_mean_max_min():
    """Среднее, максимум и минимум считаются корректно."""
    series = TimeSeries(DATA)
    assert series.mean() == pytest.approx((16.1 + 20.5 + 22.0 + 19.8) / 4)
    assert series.max_value() == 22.0
    assert series.min_value() == 16.1


def test_mean_on_empty_raises():
    """Статистика на пустом ряде вызывает ValueError (граничный случай)."""
    series = TimeSeries([])
    with pytest.raises(ValueError):
        series.mean()
    with pytest.raises(ValueError):
        series.max_value()


def test_trend():
    """Тренд: рост, падение, стабильно и ошибка на одной точке."""
    assert TimeSeries([{"date": "2026-01-01", "value": 1}, {"date": "2026-01-02", "value": 3}]).trend() == "рост"
    assert TimeSeries([{"date": "2026-01-01", "value": 5}, {"date": "2026-01-02", "value": 2}]).trend() == "падение"
    assert TimeSeries([{"date": "2026-01-01", "value": 4}, {"date": "2026-01-02", "value": 4}]).trend() == "стабильно"
    with pytest.raises(ValueError):
        TimeSeries([{"date": "2026-01-01", "value": 1}]).trend()


def test_group_by_month():
    """Группировка по месяцам возвращает средние за каждый месяц."""
    series = TimeSeries(DATA)
    groups = series.group_by_month()
    assert list(groups) == ["2026-11", "2026-12"]
    assert groups["2026-11"] == pytest.approx(16.1)
    assert groups["2026-12"] == pytest.approx((20.5 + 22.0 + 19.8) / 3)
