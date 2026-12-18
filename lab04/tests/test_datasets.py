"""Свойства входных данных и независимость от глобальной случайности."""

import random
from typing import Any

import pytest

from algolab.datasets import generate

KINDS = ("random", "sorted", "reverse", "nearly", "duplicates")


@pytest.mark.parametrize("kind", KINDS)
def test_seed_and_isolation(kind: str) -> None:
    """Два вызова воспроизводимы, объекты разные, глобальный RNG не затронут."""
    state = random.getstate()
    first = generate(kind, 150, seed=10)
    other = generate(kind, 150, seed=11)
    second = generate(kind, 150, seed=10)
    assert random.getstate() == state
    assert len(first) == 150
    assert first == second and first is not second
    assert first != other


@pytest.mark.parametrize("kind", KINDS)
def test_small_inputs(kind: str) -> None:
    """Любой тип поддерживает размеры 0, 1 и 2."""
    assert generate(kind, 0) == []
    for size in (1, 2):
        data = generate(kind, size)
        assert len(data) == size
        assert all(type(item) is int for item in data)


def test_input_shapes() -> None:
    """У четырёх порядков общий набор, у пятого — не более семи значений."""
    ordered = generate("sorted", 501)
    assert ordered == sorted(set(ordered))
    assert generate("reverse", 501) == ordered[::-1]
    shuffled = generate("random", 501)
    assert sorted(shuffled) == ordered
    assert shuffled != ordered and shuffled != ordered[::-1]

    nearly = generate("nearly", 501)
    assert sorted(nearly) == ordered
    changed = [i for i in range(501) if ordered[i] != nearly[i]]
    assert len(changed) == 10
    for i in changed:
        assert abs(ordered.index(nearly[i]) - i) == 1

    duplicates = generate("duplicates", 501)
    assert len(duplicates) == 501
    assert 1 < len(set(duplicates)) <= 7
    assert min(duplicates) >= -3 and max(duplicates) <= 3


@pytest.mark.parametrize(
    ("kind", "size", "seed", "error"),
    [
        ("other", 0, 0, ValueError),
        ("random", -1, 0, ValueError),
        ("random", 1.5, 0, TypeError),
        ("sorted", False, 0, TypeError),
        ("reverse", 10, True, TypeError),
        ("nearly", 10, None, TypeError),
        (None, 1, 0, TypeError),
    ],
)
def test_invalid_parameters(
    kind: Any, size: Any, seed: Any, error: type[Exception]
) -> None:
    """Проверить ошибку даже для пустого набора."""
    with pytest.raises(error):
        generate(kind, size, seed)
