"""Ошибки пользовательского ввода, общие для ядра и интерфейса."""


class ToolkitError(ValueError):
    """Некорректные данные в одной из команд toolkit."""


class CalculationError(ToolkitError):
    """Выражение записано неверно или не имеет числового результата."""


class ConversionError(ToolkitError):
    """Значение или единицы не позволяют выполнить перевод."""
