"""Пакет для обработки временных рядов (итоговый проект, вариант 8).

Модуль реэкспортирует основные сущности пакета через __all__.
"""

from .analyzers.analyzer import TimeSeries
from .factories.transforms import (
    create_date_range_filter,
    create_moving_average,
    create_pipeline,
    create_value_threshold_filter,
)
from .logger import setup_logging
from .pipeline.processor import TimeSeriesPipeline

__all__ = [
    "TimeSeries",
    "TimeSeriesPipeline",
    "create_date_range_filter",
    "create_value_threshold_filter",
    "create_moving_average",
    "create_pipeline",
    "setup_logging",
]

__version__ = "1.0.0"
