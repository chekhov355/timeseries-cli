"""Класс-конвейер: загрузка -> фильтрация -> сглаживание -> сохранение (ЛР 8, 10)."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..analyzers.analyzer import TimeSeries
from ..decorators.tools import measure_time
from ..factories.transforms import Transform

Record = Dict[str, Any]


class TimeSeriesPipeline:
    """Конвейер последовательной обработки временного ряда.

    Хранит пути к файлам и цепочку трансформаций, выполняет шаги
    load -> process -> save.
    """

    def __init__(
        self,
        input_path: str,
        output_path: str,
        transforms: Optional[List[Transform]] = None,
    ) -> None:
        """Создаёт конвейер.

        Args:
            input_path: путь к входному файлу (.json или .csv).
            output_path: путь к выходному JSON-файлу.
            transforms: начальная цепочка трансформаций (фабрик).
        """
        self._input_path = Path(input_path)
        self._output_path = Path(output_path)
        self._transforms: List[Transform] = list(transforms or [])
        self._series: Optional[TimeSeries] = None

    @property
    def series(self) -> Optional[TimeSeries]:
        """Загруженный ряд (None до вызова load)."""
        return self._series

    def add_transform(self, transform: Transform) -> None:
        """Добавляет трансформацию в конец цепочки."""
        self._transforms.append(transform)

    @measure_time
    def load(self) -> TimeSeries:
        """Загружает ряд, определяя формат по расширению файла.

        Returns:
            Загруженный объект TimeSeries (записи отсортированы по дате).

        Raises:
            FileNotFoundError: файл не существует.
            ValueError: формат файла не поддерживается.
        """
        if not self._input_path.exists():
            raise FileNotFoundError(f"Файл не найден: {self._input_path}")
        suffix = self._input_path.suffix.lower()
        if suffix == ".json":
            series = TimeSeries.from_json(self._input_path)
        elif suffix == ".csv":
            series = TimeSeries.from_csv(self._input_path)
        else:
            raise ValueError(f"Неподдерживаемый формат файла: {suffix}")
        # Конвейер: загрузка -> (сортировка по дате) -> фильтрация -> сглаживание
        series = TimeSeries(sorted(series, key=lambda record: record["date"]))
        self._series = series
        return series

    @measure_time
    def process(self) -> List[Record]:
        """Применяет цепочку трансформаций к загруженному ряду.

        Returns:
            Список записей после всех трансформаций.

        Raises:
            RuntimeError: если load() ещё не вызывался.
        """
        if self._series is None:
            raise RuntimeError("Сначала вызовите load()")
        records = sorted(self._series, key=lambda record: record["date"])
        for transform in self._transforms:
            records = transform(records)
        return records

    @measure_time
    def save(self, records: List[Record]) -> Path:
        """Сохраняет записи в выходной JSON-файл и возвращает путь."""
        self._output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._output_path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
        return self._output_path
