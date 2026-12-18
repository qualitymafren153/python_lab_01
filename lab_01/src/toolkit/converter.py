"""Перевод длины, массы и температуры между единицами одной группы."""

from decimal import Decimal, InvalidOperation
from math import isfinite

from toolkit.constants import ABSOLUTE_ZERO, KNOWN_UNITS, LENGTH_IN_MM, MASS_IN_G
from toolkit.errors import ConversionError


def _parse_value(value: str | float) -> Decimal:
    """Проверить числовой ввод до пересчёта и округления до float."""
    try:
        approximate = float(value)
        number = Decimal(str(value))
    except (ValueError, OverflowError, InvalidOperation) as error:
        raise ConversionError(f"Неверное числовое значение {value!r}.") from error
    if not isfinite(approximate):
        raise ConversionError("Требуется конечное число в диапазоне float.")
    return number


def _temperature(value: Decimal, source: str, target: str) -> Decimal:
    """Пересчитать температуру по расстоянию от абсолютного нуля."""
    if value < ABSOLUTE_ZERO[source]:
        raise ConversionError("Температура ниже абсолютного нуля.")
    if source == target:
        return value

    difference = value - ABSOLUTE_ZERO[source]
    if source == "f":
        difference = difference * 5 / 9
    elif target == "f":
        difference = difference * 9 / 5
    return difference + ABSOLUTE_ZERO[target]


def convert(value: str | float, source: str, target: str) -> float:
    """Перевести значение из source в target без учёта регистра единиц."""
    number = _parse_value(value)
    source, target = source.lower(), target.lower()
    for unit in (source, target):
        if unit not in KNOWN_UNITS:
            raise ConversionError(f"Неизвестная единица «{unit}».")

    if source in LENGTH_IN_MM and target in LENGTH_IN_MM:
        result = number * LENGTH_IN_MM[source] / LENGTH_IN_MM[target]
    elif source in MASS_IN_G and target in MASS_IN_G:
        result = number * MASS_IN_G[source] / MASS_IN_G[target]
    elif source in ABSOLUTE_ZERO and target in ABSOLUTE_ZERO:
        result = _temperature(number, source, target)
    else:
        raise ConversionError(f"Несовместимые единицы «{source}» и «{target}».")

    converted = float(result)
    if not isfinite(converted):
        raise ConversionError("Результат выходит за диапазон float.")
    return converted
