"""Замеры двух сортировок и формирование отчёта Markdown."""

import platform
from collections.abc import Callable
from statistics import median
from time import perf_counter_ns

from .constants import KINDS, REPEATS, SEED, SIZES
from .datasets import generate
from .sorting import insertion_sort, merge_sort


def measure(sort: Callable[[list[int]], list[int]], values: list[int]) -> list[int]:
    """Измерить только вызов сортировки, каждый раз на новой копии."""
    samples = []
    for _ in range(REPEATS):
        data = values.copy()
        start = perf_counter_ns()
        result = sort(data)
        elapsed = perf_counter_ns() - start
        samples.append(elapsed)
        # Освобождение результата не должно попасть в замер следующего вызова.
        del result
    return samples


def benchmark_report() -> str:
    """Сформировать таблицу замеров и роста медианы для каждого вида входа."""
    lines = [
        "# Сравнение сортировок",
        "",
        f"{platform.python_implementation()} {platform.python_version()}, "
        f"{platform.system()} {platform.machine()}. Seed {SEED}, повторов {REPEATS}.",
        "Время измерено perf_counter_ns. Копирование входа и генерация исключены.",
        "Рост — отношение медианы к предыдущему размеру для того же входа и метода.",
        "",
        "| Вход | n | Метод | Замеры, нс | Медиана, мс | Рост |",
        "| --- | ---: | --- | --- | ---: | ---: |",
    ]
    for kind in KINDS:
        previous: dict[str, float] = {}
        for size in SIZES:
            values = generate(kind, size, SEED)
            for sort in (insertion_sort, merge_sort):
                samples = measure(sort, values)
                name = sort.__name__
                middle = median(samples)
                growth = (
                    f"{middle / previous[name]:.2f}×" if previous.get(name) else "—"
                )
                previous[name] = middle
                raw = ", ".join(map(str, samples))
                lines.append(
                    f"| {kind} | {size} | {name} | {raw} | "
                    f"{middle / 1_000_000:.6f} | {growth} |"
                )
    return "\n".join(lines)
