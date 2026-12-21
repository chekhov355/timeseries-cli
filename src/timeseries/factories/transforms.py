"""Фабрики-замыкания для фильтрации и преобразования временных рядов (ЛР 8).

Каждая фабрика принимает параметры и возвращает замыкание — функцию одного
аргумента records (список словарей {"date": ..., "value": ...}), пригодную
для передачи в конвейер create_pipeline.
"""

import logging
from typing import Any, Callable, Dict, List, Optional

from ..decorators.tools import log_calls

logger = logging.getLogger("timeseries.factories")

Record = Dict[str, Any]
Transform = Callable[[List[Record]], List[Record]]


@log_calls
def create_date_range_filter(
    start: Optional[str] = None, end: Optional[str] = None
) -> Transform:
    """Фабрика фильтра по диапазону дат.

    Args:
        start: нижняя граница (включительно), формат YYYY-MM-DD, или None.
        end: верхняя граница (включительно) или None.

    Returns:
        Замыкание, оставляющее записи с датой внутри диапазона.
    """

    def date_range_filter(records: List[Record]) -> List[Record]:
        """Оставляет записи, даты которых попадают в диапазон [start, end]."""
        result = []
        for record in records:
            date = str(record.get("date", ""))
            if start is not None and date < start:
                continue
            if end is not None and date > end:
                continue
            result.append(record)
        logger.debug("date_range_filter: осталось %d записей", len(result))
        return result

    return date_range_filter


@log_calls
def create_value_threshold_filter(min_value: float) -> Transform:
    """Фабрика фильтра по минимальному значению.

    Args:
        min_value: порог; записи со значением меньше порога отбрасываются.

    Returns:
        Замыкание, оставляющее записи со значением >= min_value.
    """

    def value_threshold_filter(records: List[Record]) -> List[Record]:
        """Оставляет записи, значение которых не ниже порога."""
        result = [record for record in records if float(record["value"]) >= min_value]
        logger.debug("value_threshold_filter: осталось %d записей", len(result))
        return result

    return value_threshold_filter


@log_calls
def create_moving_average(window_size: int) -> Transform:
    """Фабрика скользящего среднего.

    Args:
        window_size: размер окна (целое число >= 1).

    Returns:
        Замыкание, превращающее ряд в сглаженный: для каждой позиции
        i >= window_size - 1 создаётся запись {"date", "value"} со средним
        значением по окну из последних window_size точек.

    Raises:
        ValueError: если window_size <= 0 (возникает при вызове замыкания).
    """

    def moving_average(records: List[Record]) -> List[Record]:
        """Сглаживает ряд скользящим средним с окном window_size."""
        if window_size <= 0:
            raise ValueError("Размер окна должен быть положительным числом")
        result: List[Record] = []
        for i in range(window_size - 1, len(records)):
            window = [float(r["value"]) for r in records[i - window_size + 1 : i + 1]]
            result.append({"date": records[i]["date"], "value": sum(window) / len(window)})
        logger.debug("moving_average: сглажено до %d точек", len(result))
        return result

    return moving_average


@log_calls
def create_pipeline(transforms: List[Transform]) -> Transform:
    """Фабрика конвейера.

    Args:
        transforms: список замыканий-трансформаций.

    Returns:
        Замыкание, применяющее трансформации к данным последовательно.
    """

    def pipeline(records: List[Record]) -> List[Record]:
        """Применяет все трансформации по порядку."""
        data = records
        for transform in transforms:
            data = transform(data)
        logger.debug("pipeline: обработано %d записей", len(data))
        return data

    return pipeline
