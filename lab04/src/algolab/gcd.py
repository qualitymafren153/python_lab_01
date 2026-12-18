"""Алгоритм Евклида для целых чисел."""


def _check_arguments(a: int, b: int) -> None:
    """Исключить также bool, хотя в Python это подкласс int."""
    if type(a) is not int or type(b) is not int:
        raise TypeError("Для НОД нужны два целых числа")


def gcd_iterative(a: int, b: int) -> int:
    """Вернуть неотрицательный НОД, включая НОД(0, 0) = 0."""
    _check_arguments(a, b)
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def gcd_recursive(a: int, b: int) -> int:
    """Вычислить тот же НОД рекурсивно в пределах глубины стека Python."""
    _check_arguments(a, b)
    if b == 0:
        return abs(a)
    return gcd_recursive(b, a % b)
