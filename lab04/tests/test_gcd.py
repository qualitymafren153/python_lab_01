"""Сравнение двух вариантов алгоритма Евклида с эталоном."""

import math
from collections.abc import Callable
from typing import Any

import pytest

from algolab.gcd import gcd_iterative, gcd_recursive


@pytest.mark.parametrize("gcd", [gcd_iterative, gcd_recursive])
@pytest.mark.parametrize(
    ("a", "b"),
    [
        (0, 0),
        (0, -9),
        (-7, 0),
        (21, 21),
        (48, 18),
        (-14, 21),
        (-5, -12),
        (17, -34),
        (2**200, 3 * 2**120),
    ],
)
def test_gcd(gcd: Callable[[int, int], int], a: int, b: int) -> None:
    """Проверить нули, знаки, взаимно простые и большие числа."""
    assert gcd(a, b) == math.gcd(a, b)


@pytest.mark.parametrize("gcd", [gcd_iterative, gcd_recursive])
@pytest.mark.parametrize("bad", [True, 1.0, "0", None])
def test_invalid_arguments(gcd: Callable[[int, int], int], bad: Any) -> None:
    """Валидация должна предшествовать даже базовому случаю."""
    with pytest.raises(TypeError):
        gcd(bad, 0)
    with pytest.raises(TypeError):
        gcd(1, bad)
