# Лабораторные работы по Python

| Работа | Пакет | Материалы |
| --- | --- | --- |
| 1. Калькулятор и конвертер величин | [toolkit](lab_01/src/toolkit/) | [Запуск и тесты](lab_01/README.md) · [Отчёт](lab_01/report.pdf) |
| 2. Потоковый анализ журналов CSV и JSONL | [streamstats](lab_02/src/streamstats/) | [Запуск и тесты](lab_02/README.md) · [Отчёт](lab_02/report.pdf) |
| 3. Каталог медиатеки | [catalog](lab03/src/catalog/) | [Запуск и тесты](lab03/README.md) · [Отчёт](lab03/report.pdf) |
| 4. Алгоритмы и структуры данных | [algolab](lab04/src/algolab/) | [Запуск и тесты](lab04/README.md) · [Отчёт](lab04/report.pdf) · [Замеры](lab04/benchmark.md) |

## Установка и проверка

Каждая работа устанавливается отдельно. Нужны uv и Python 3.12.
Для первой работы выполните из корня репозитория

```sh
cd lab_01
uv sync --locked --python 3.12 --no-editable
source .venv/bin/activate
python -m toolkit --help
python -m pytest
ruff check .
mypy src tests
```

Для другой работы откройте её папку и следуйте инструкции в README.
После изменения исходников повторите установку через `uv sync --locked --no-editable`.

## Проверки Git

Общая конфигурация pre-commit проверяет типы в окружении каждой работы.
Для установки и запуска проверок из корня выполните

```sh
uv run --project lab04 --locked --no-editable pre-commit install
uv run --project lab04 --locked --no-editable pre-commit run --all-files
```
