# Лабораторная работа № 1. Консольный набор утилит

Пакет `toolkit` вычисляет арифметические выражения и переводит величины между единицами длины, массы и температуры. Для работы хватает стандартной библиотеки Python.

[Установка и примеры](lab_01/README.md) · [Исходники](lab_01/src/) · [Тесты](lab_01/tests/) · [Отчёт](lab_01/report.pdf)

## Проверка

```bash
cd lab_01
uv sync --locked --no-editable --python 3.12
source .venv/bin/activate
python -m pytest
ruff check .
mypy src tests
```
