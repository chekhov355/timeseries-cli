#!/usr/bin/env bash
# Примеры запуска утилиты timeseries-cli

echo "=== 1. Фильтрация по датам и сохранение ==="
python main.py -i data/timeseries.json --mode process --start-date 2026-12-02 --end-date 2026-12-05

echo "=== 2. Фильтр по порогу + сглаживание ==="
python main.py -i data/timeseries.json --mode process --min-value 21.0 --window 3 -o data/output.json

echo "=== 3. Анализ: фильтр, тренд, месяцы ==="
python main.py -i data/timeseries.json --mode analyze --min-value 21.0

echo "=== 4. Статистика со сглаживанием ==="
python main.py -i data/timeseries.json --mode stats --window 3

echo "=== 5. Подробный вывод (DEBUG-логи) ==="
python main.py -i data/timeseries.csv --mode stats -v
