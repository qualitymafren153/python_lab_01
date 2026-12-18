"""Проверки единиц, физических ограничений и типа результата."""

import pytest

from toolkit.converter import convert
from toolkit.errors import ConversionError


@pytest.mark.parametrize(
    ("value", "source", "target", "expected"),
    [
        (1000, "mm", "m", 1),
        (1.25, "KM", "cm", 125_000),
        (50, "cm", "MM", 500),
        (1.5, "kg", "g", 1500),
        (250, "G", "kg", 0.25),
        (5, "m", "m", 5),
        (0, "c", "f", 32),
        (212, "F", "C", 100),
        (273.15, "c", "k", 546.30),
        (273.15, "k", "c", 0),
        (32, "f", "k", 273.15),
        (373.15, "k", "f", 212),
    ],
)
def test_conversion(value: float, source: str, target: str, expected: float) -> None:
    """Результат во всех группах и при совпадении единиц имеет тип float."""
    result = convert(value, source, target)
    assert isinstance(result, float)
    assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    ("value", "source", "target", "expected"),
    [(-273.15, "c", "k", 0), (-459.67, "f", "k", 0), (0, "k", "f", -459.67)],
)
def test_absolute_zero(value: float, source: str, target: str, expected: float) -> None:
    """Сама нижняя граница разрешена во всех шкалах."""
    assert convert(value, source, target) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("value", "source", "target"),
    [(-273.151, "c", "f"), (-459.671, "f", "c"), (-1, "k", "c"), (-0.01, "K", "K")],
)
def test_below_absolute_zero(value: float, source: str, target: str) -> None:
    """Проверка температуры действует и при переводе в ту же шкалу."""
    with pytest.raises(ConversionError, match="абсолютного нуля"):
        convert(value, source, target)


@pytest.mark.parametrize(
    ("source", "target"),
    [
        ("kg", "m"),
        ("c", "km"),
        ("g", "f"),
    ],
)
def test_incompatible_units(source: str, target: str) -> None:
    """Две известные единицы из разных групп несовместимы."""
    with pytest.raises(ConversionError, match="Несовместимые"):
        convert(1, source, target)


@pytest.mark.parametrize(("source", "target"), [("xyz", "m"), ("kg", "xyz")])
def test_unknown_unit(source: str, target: str) -> None:
    """Проверяются обе единицы конвертации."""
    with pytest.raises(ConversionError, match="Неизвестная"):
        convert(1, source, target)


@pytest.mark.parametrize(
    "value", ["abc", "", "1.2.3", "1__2", "NaN", "inf", "-Infinity", "1e309"]
)
def test_invalid_value(value: str) -> None:
    """Некорректная запись, бесконечность и NaN запрещены."""
    with pytest.raises(ConversionError):
        convert(value, "m", "km")


def test_conversion_overflow() -> None:
    """Конечный ввод может дать слишком большое значение в другой единице."""
    with pytest.raises(ConversionError, match="диапазон"):
        convert("1e308", "km", "mm")


def test_exact_temperature_limit() -> None:
    """Округление до float не должно скрывать нарушение нижней границы."""
    value = "-273.150000000000001"
    assert float(value) == -273.15
    with pytest.raises(ConversionError, match="абсолютного нуля"):
        convert(value, "c", "k")
