"""Порядок, неизменность входа и выбор по рангу."""

from collections.abc import Callable
from random import Random
from typing import Any

import pytest

from algolab.datasets import generate
from algolab.sorting import insertion_sort, merge_sort, quickselect

type Sort = Callable[..., list[Any]]


@pytest.mark.parametrize("sort", [insertion_sort, merge_sort])
@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([], []),
        ([7], [7]),
        ([-1, 0, 3], [-1, 0, 3]),
        ([4, 3, 2, 1], [1, 2, 3, 4]),
        ([0, -8, 3, -8, 0], [-8, -8, 0, 0, 3]),
        ([5, 5, 5], [5, 5, 5]),
    ],
)
def test_new_sorted_list(sort: Sort, values: list[int], expected: list[int]) -> None:
    """Результат — отдельный список даже для пустого и упорядоченного входа."""
    before = values.copy()
    result = sort(values)
    assert result == expected
    assert result is not values
    assert values == before


@pytest.mark.parametrize("sort", [insertion_sort, merge_sort])
def test_against_reference(sort: Sort) -> None:
    """Сравнить с библиотечным эталоном на независимых случайных массивах."""
    rng = Random(107)
    for size in (2, 3, 9, 32, 127, 500):
        for _ in range(5):
            data = [rng.randint(-30, 30) for _ in range(size)]
            before = data.copy()
            assert sort(data) == sorted(before)
            assert data == before


@pytest.mark.parametrize("sort", [insertion_sort, merge_sort])
def test_stability_and_key(sort: Sort) -> None:
    """При равных ключах сохранить порядок записей, в том числе из разных половин."""
    records = [(2, "z"), (1, "b"), (2, "a"), (1, "a"), (2, "x")]
    before = records.copy()
    calls = []

    def group(record: tuple[int, str]) -> int:
        """Подсчитать обращения к ключу записи."""
        calls.append(record)
        return record[0]

    assert sort(records, key=group) == [
        (1, "b"),
        (1, "a"),
        (2, "z"),
        (2, "a"),
        (2, "x"),
    ]
    assert records == before
    assert calls == before


@pytest.mark.parametrize("sort", [insertion_sort, merge_sort])
def test_sort_errors(sort: Sort) -> None:
    """Неверный контейнер, несравнимые данные и неверный ключ дают TypeError."""
    with pytest.raises(TypeError):
        sort((1, 2))
    with pytest.raises(TypeError):
        sort([2, "1"])
    with pytest.raises(TypeError):
        sort([], key=42)
    with pytest.raises(TypeError):
        sort([1, 2], key=lambda x: {x: x})


@pytest.mark.parametrize("sort", [insertion_sort, merge_sort])
def test_failing_key(sort: Sort) -> None:
    """Ошибка пользовательского ключа сохраняет исходные данные."""
    values = [5, 0, 2]
    with pytest.raises(ZeroDivisionError):
        sort(values, key=lambda x: 1 / x)
    assert values == [5, 0, 2]


@pytest.mark.parametrize("values", [[0], [1, 1, 1], [2, 8, 2, 3, -5], [4, 3, 2, 1]])
def test_quickselect_all_ranks(values: list[int]) -> None:
    """Каждый ранг, включая крайние и повторяющиеся, совпадает с эталоном."""
    before = values.copy()
    for k, expected in enumerate(sorted(before), start=1):
        assert quickselect(values, k) == expected
        assert values == before


@pytest.mark.parametrize(("values", "k"), [([], 1), ([0], 0), ([0], -1), ([0], 2)])
def test_bad_rank(values: list[int], k: int) -> None:
    """Несуществующий ранг недопустим."""
    with pytest.raises(ValueError):
        quickselect(values, k)


@pytest.mark.parametrize(
    ("values", "k"), [([1], True), ([1], 1.0), ([False], 1), ([1, "2"], 1), ((1,), 1)]
)
def test_quickselect_types(values: Any, k: Any) -> None:
    """Проверить типы ранга, контейнера и самих элементов."""
    with pytest.raises(TypeError):
        quickselect(values, k)


@pytest.mark.parametrize(
    "kind", ["random", "sorted", "reverse", "nearly", "duplicates"]
)
def test_merge_comparison_bound(kind: str) -> None:
    """Для 1024 элементов проверить границу в 10 уровней по 1024 сравнения."""
    comparisons = 0

    class Key:
        """Ключ, поддерживающий только строгое сравнение."""

        def __init__(self, value: int) -> None:
            """Запомнить целое значение."""
            self.value = value

        def __lt__(self, other: "Key") -> bool:
            """Сосчитать одно сравнение ключей."""
            nonlocal comparisons
            comparisons += 1
            return self.value < other.value

    data = generate(kind, 1024)
    expected = sorted(data)
    assert merge_sort(data, key=Key) == expected
    assert 0 < comparisons <= 1024 * 10
