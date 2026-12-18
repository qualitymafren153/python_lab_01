"""Проверки разбора выражений и арифметики."""

from decimal import Decimal

import pytest

from toolkit.calculator import _Parser, calculate, tokenize
from toolkit.errors import CalculationError


def test_tokenize_keeps_sign_separate() -> None:
    """Роль минуса определяет контекст, поэтому знак остаётся отдельным токеном."""
    assert tokenize(" 12.5 * -3 ") == [Decimal("12.5"), "*", "-", Decimal(3)]


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2+3*4", "2 3 4 * +"),
        ("(2+3)*4", "2 3 + 4 *"),
        ("2*-3", "2 3 neg *"),
    ],
)
def test_rpn_order(expression: str, expected: str) -> None:
    """Проверить порядок операций до выполнения арифметики."""
    rpn = _Parser(tokenize(expression)).validate()
    assert " ".join(map(str, rpn)) == expected


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2+3*4", "14"),
        ("10 / 4", "2.5"),
        ("2 * -3", "-6"),
        ("1+-2", "-1"),
        ("1 - -2", "3"),
        ("+4 * +2", "8"),
        ("-1.25 + .5", "-0.75"),
        ("8/4/2", "1"),
        ("10-3-2", "5"),
        ("(2+3)*4", "20"),
        ("-(3 - 10 / (2 + 3))", "-1"),
        ("0.1+0.2", "0.3"),
        ("1/3", "0." + "3" * 28),
    ],
)
def test_calculate(expression: str, expected: str) -> None:
    """Проверить значение с учётом приоритета, знаков и точности Decimal."""
    assert calculate(expression) == Decimal(expected)


def test_unary_minus_preserves_all_digits() -> None:
    """Смена знака не округляет число длиннее 28 значащих цифр."""
    number = 10**28 + 1
    assert calculate(f"-{number}") == -number
    assert calculate(f"-{number} + {number}") == 0
    assert calculate(f"{number} + -{number}") == 0
    assert calculate(f"-(-{number})") == number


def test_exact_cancellation_in_denominator() -> None:
    """Противоположные числа в знаменателе дают точный ноль."""
    number = 10**28 + 1
    with pytest.raises(CalculationError, match="Деление на ноль"):
        calculate(f"1/(-{number}+{number})")


def test_round_half_even() -> None:
    """Ровно посередине выбирается чётная 28-я цифра в обоих направлениях."""
    even = 1_000_000_000_000_000_000_000_000_002
    assert calculate(f"{even} + 0.5") == even
    assert calculate(f"{even + 1} + 0.5") == even + 2


@pytest.mark.parametrize(
    "expression",
    [
        "",
        " \t",
        "2+a",
        "2*/3",
        "2+",
        "*2",
        "--3",
        "1 2",
        "1.2.3",
        "()",
        "(2",
        "2)",
        "2(3)",
    ],
)
def test_invalid_expression(expression: str) -> None:
    """Ошибки записи должны обнаруживаться до вычисления."""
    with pytest.raises(CalculationError):
        calculate(expression)


def test_validation_precedes_calculation() -> None:
    """Пропуск в конце выражения обнаруживается раньше деления на ноль."""
    with pytest.raises(CalculationError, match="операнд"):
        calculate("1/0+")


@pytest.mark.parametrize("expression", ["1/0", "1/-0.0", "10/(3-3)"])
def test_division_by_zero(expression: str) -> None:
    """Проверить ноль в том числе в результате вложенного выражения."""
    with pytest.raises(CalculationError, match="Деление на ноль"):
        calculate(expression)
