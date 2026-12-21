# timeseries-cli — обработчик временных рядов

Итоговый проект по курсу "Язык программирования: Python" (вариант 8:
обработчик временных рядов).

## Требования

- Python 3.10+
- Зависимости — в `requirements.txt` (`pip install -r requirements.txt`)

## Описание

Консольная утилита для анализа данных с временными метками: фильтрация
по диапазону дат, фильтр по порогу значения, сглаживание скользящим
средним, расчёт статистики (среднее, минимум, максимум), определение
тренда (рост/падение) и группировка по месяцам. Подходит для
температуры, курсов валют, количества посетителей и любых подобных рядов.

## Структура проекта

```
timeseries-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py                  # точка входа — CLI
├── data/
│   ├── timeseries.json      # пример входных данных (коммитится)
│   ├── timeseries.csv       # пример данных в CSV (коммитится)
│   ├── output.json          # результат (в .gitignore)
│   └── app.log              # журнал (в .gitignore)
├── src/
│   └── timeseries/
│       ├── __init__.py      # реэкспорт + __version__
│       ├── logger.py        # настройка логирования (ЛР 11)
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transforms.py    # фабрики-замыкания (ЛР 8)
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py         # декораторы (ЛР 8)
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py      # класс-анализатор (ЛР 7, 9)
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py     # класс-конвейер (ЛР 8)
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── examples/
    └── demo_usage.sh       # примеры запуска
```

## Формат входного файла

JSON — список словарей с полями `date` (YYYY-MM-DD) и `value` (число):

```json
[
  {"date": "2026-12-01", "value": 20.5},
  {"date": "2026-12-02", "value": 22.0}
]
```

Также поддерживается CSV с заголовком `date,value`:

```
date,value
2026-12-01,20.5
2026-12-02,22.0
```

## Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | str (обязательный) | путь к входному файлу (.json/.csv) |
| `--output` | `-o` | str | путь к выходному файлу (по умолчанию `data/output.json`) |
| `--mode` | `-m` | choice (обязательный) | режим: `process` / `analyze` / `stats` |
| `--verbose` | `-v` | флаг | уровень логирования DEBUG вместо INFO |
| `--start-date` | — | str | начало диапазона дат (YYYY-MM-DD) |
| `--end-date` | — | str | конец диапазона дат (YYYY-MM-DD) |
| `--min-value` | — | float | порог значения |
| `--window` | — | int | размер окна скользящего среднего |
| `--log-file` | — | str | путь к журналу (по умолчанию `data/app.log`) |

## Примеры запуска

```bash
python main.py -i data/timeseries.json --mode process --start-date 2026-12-02 --end-date 2026-12-05
python main.py -i data/timeseries.json --mode process --min-value 21.0 --window 3 -o data/output.json
python main.py -i data/timeseries.json --mode analyze --min-value 21.0
python main.py -i data/timeseries.json --mode stats --window 3
python main.py -i data/timeseries.csv --mode stats -v
```

Коды выхода: `0` — успех, `1` — непредвиденная ошибка, `2` — файл не найден,
`3` — некорректный формат данных.

## Запуск тестов и профилирование

```bash
pip install -r requirements.txt

# тесты
python -m pytest tests/ -v

# покрытие кода (должно быть >= 70%)
coverage run -m pytest tests/
coverage report --include="src/*"

# профилирование cProfile
python -m cProfile -s cumulative main.py -i data/timeseries.json --mode stats

# замер времени timeit (в примерах ниже)
python - <<'EOF'
import timeit, sys
sys.path.insert(0, "src")
from timeseries import create_moving_average, create_value_threshold_filter
data = [{"date": f"2026-12-{d:02d}", "value": 20 + d} for d in range(1, 29)]
print("moving_average:", timeit.timeit(lambda: create_moving_average(3)(data), number=1000))
print("value_threshold:", timeit.timeit(lambda: create_value_threshold_filter(21)(data), number=1000))
EOF
```

## Автор

- Репозиторий: https://github.com/chekhov355/timeseries-cli
- Автор: Кропачев Иван
- Группа: ИТ-4
