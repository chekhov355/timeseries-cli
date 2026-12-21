"""Класс-анализатор временных рядов (ЛР 7, 9).

Класс TimeSeries хранит ряд, поддерживает альтернативные конструкторы
(@classmethod) и магические методы __len__, __str__, __call__, __getitem__,
__iter__.
"""

import csv
import json
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Union


class TimeSeries:
    """Временной ряд с полями "date" и "value" в каждой записи.

    Инкапсуляция: данные хранятся в приватном атрибуте _records,
    наружу отдаются копии и агрегаты.
    """

    def __init__(self, records: List[Dict[str, Any]]) -> None:
        """Создаёт ряд из списка словарей с ключами date и value."""
        self._records: List[Dict[str, Any]] = [dict(record) for record in records]

    # --- Альтернативные конструкторы (ЛР 9) ---

    @classmethod
    def from_json(cls, path: Union[str, Path]) -> "TimeSeries":
        """Загружает ряд из JSON-файла (список словарей).

        Raises:
            FileNotFoundError: файл не существует.
            json.JSONDecodeError: файл не является корректным JSON.
            ValueError: JSON не содержит список записей.
        """
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("JSON-файл должен содержать список записей")
        return cls(data)

    @classmethod
    def from_csv(cls, path: Union[str, Path]) -> "TimeSeries":
        """Загружает ряд из CSV-файла с заголовком date,value.

        Raises:
            FileNotFoundError: файл не существует.
            ValueError: в CSV нет колонок date/value.
        """
        records: List[Dict[str, Any]] = []
        with open(path, "r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None or not {"date", "value"} <= set(reader.fieldnames):
                raise ValueError("CSV-файл должен содержать колонки 'date' и 'value'")
            for row in reader:
                records.append({"date": row["date"], "value": float(row["value"])})
        return cls(records)

    # --- Магические методы (ЛР 7) ---

    def __len__(self) -> int:
        """Количество записей в ряде."""
        return len(self._records)

    def __iter__(self) -> Iterator[Dict[str, Any]]:
        """Итерация по записям ряда."""
        return iter(self._records)

    def __getitem__(self, index: int) -> Dict[str, Any]:
        """Доступ к записи по индексу."""
        return self._records[index]

    def __str__(self) -> str:
        """Краткое описание ряда."""
        if not self._records:
            return "TimeSeries(0 записей)"
        first, last = self._records[0]["date"], self._records[-1]["date"]
        return f"TimeSeries({len(self)} записей, {first} — {last})"

    def __call__(self, index: Optional[int] = None) -> Any:
        """Без аргумента — список значений ряда; с индексом — конкретная запись."""
        if index is None:
            return [record["value"] for record in self._records]
        return self._records[index]

    # --- Статистика ---

    def values(self) -> List[float]:
        """Список значений ряда."""
        return [float(record["value"]) for record in self._records]

    def mean(self) -> float:
        """Среднее значение ряда.

        Raises:
            ValueError: если ряд пуст.
        """
        values = self.values()
        if not values:
            raise ValueError("Невозможно посчитать среднее для пустого ряда")
        return sum(values) / len(values)

    def max_value(self) -> float:
        """Максимальное значение ряда.

        Raises:
            ValueError: если ряд пуст.
        """
        values = self.values()
        if not values:
            raise ValueError("Ряд пуст")
        return max(values)

    def min_value(self) -> float:
        """Минимальное значение ряда.

        Raises:
            ValueError: если ряд пуст.
        """
        values = self.values()
        if not values:
            raise ValueError("Ряд пуст")
        return min(values)

    def trend(self) -> str:
        """Тренд ряда: "рост", "падение" или "стабильно".

        Сравниваются первая и последняя точки; расхождение меньше 1e-9
        считается стабильным.

        Raises:
            ValueError: если в ряде меньше двух точек.
        """
        if len(self._records) < 2:
            raise ValueError("Для расчёта тренда нужно минимум две точки")
        first, last = self.values()[0], self.values()[-1]
        if last > first + 1e-9:
            return "рост"
        if last < first - 1e-9:
            return "падение"
        return "стабильно"

    def group_by_month(self) -> Dict[str, float]:
        """Группировка по месяцам.

        Returns:
            Словарь "YYYY-MM" -> среднее значение за месяц (месяцы отсортированы).
        """
        buckets: Dict[str, List[float]] = {}
        for record in self._records:
            month = str(record["date"])[:7]
            buckets.setdefault(month, []).append(float(record["value"]))
        return {month: sum(vals) / len(vals) for month, vals in sorted(buckets.items())}
