"""Воспроизводимые наборы данных для сравнения сортировок."""

from random import Random

from .constants import KINDS, SEED


def generate(kind: str, size: int, seed: int = SEED) -> list[int]:
    """Создать целочисленный набор с локальным генератором случайных чисел."""
    if not isinstance(kind, str) or type(size) is not int or type(seed) is not int:
        raise TypeError("Нужны строка kind и целые size, seed")
    if size < 0:
        raise ValueError("Размер не может быть отрицательным")
    if kind not in KINDS:
        raise ValueError(f"Неизвестный тип набора: {kind}")

    rng = Random(seed)
    if kind == "duplicates":
        return [rng.randint(-3, 3) for _ in range(size)]

    # Четыре порядка одного набора. Случайные шаги меняют и отсортированный вход.
    values = []
    current = -size
    for _ in range(size):
        current += rng.randint(1, 3)
        values.append(current)

    if kind == "random":
        rng.shuffle(values)
    elif kind == "reverse":
        values.reverse()
    elif kind == "nearly" and size >= 2:
        for i in rng.sample(range(0, size - 1, 2), max(1, size // 100)):
            values[i], values[i + 1] = values[i + 1], values[i]
    return values
