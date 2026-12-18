"""Стабильные сортировки. Обе возвращают новый список."""

from collections.abc import Callable
from typing import Any


def _with_keys[T](
    values: list[T], key: Callable[[T], Any] | None
) -> list[tuple[Any, T]]:
    """Сохранить ключ каждого элемента ровно один раз, не трогая вход."""
    if not isinstance(values, list):
        raise TypeError("Ожидается список")
    if key is None:
        return [(value, value) for value in values]
    if not callable(key):
        raise TypeError("key должен быть функцией или None")
    return [(key(value), value) for value in values]


def insertion_sort[T](
    values: list[T], *, key: Callable[[T], Any] | None = None
) -> list[T]:
    """Вставить каждый элемент в уже упорядоченный префикс."""
    items = _with_keys(values, key)
    for i in range(1, len(items)):
        current = items[i]
        j = i
        while j > 0 and current[0] < items[j - 1][0]:
            items[j] = items[j - 1]
            j -= 1
        items[j] = current
    return [value for _, value in items]


def merge_sort[T](values: list[T], *, key: Callable[[T], Any] | None = None) -> list[T]:
    """Вернуть элементы в порядке возрастания ключей методом слияния."""
    ordered = _sort_pairs(_with_keys(values, key))
    return [value for _, value in ordered]


def _sort_pairs[T](items: list[tuple[Any, T]]) -> list[tuple[Any, T]]:
    """Упорядочить половины и слить их, при равенстве выбирая слева."""
    if len(items) < 2:
        return items
    middle = len(items) // 2
    left = _sort_pairs(items[:middle])
    right = _sort_pairs(items[middle:])
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if right[j][0] < left[i][0]:
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def quickselect(values: list[int], k: int) -> int:
    """Найти k-е наименьшее целое число, считая с 1 и учитывая повторы."""
    if not isinstance(values, list) or any(type(x) is not int for x in values):
        raise TypeError("Ожидается список целых чисел")
    if type(k) is not int:
        raise TypeError("Номер k должен быть целым")
    if not 1 <= k <= len(values):
        raise ValueError("Нужно 1 <= k <= длина списка")

    while True:
        pivot = values[len(values) // 2]
        smaller = [x for x in values if x < pivot]
        larger = [x for x in values if x > pivot]
        # Ранги между двумя частями принадлежат всем копиям pivot.
        last_equal = len(values) - len(larger)
        if k <= len(smaller):
            values = smaller
        elif k > last_equal:
            k -= last_equal
            values = larger
        else:
            return pivot
