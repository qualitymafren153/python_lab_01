"""Методика измерений без зависимости от скорости компьютера."""

from collections.abc import Callable

import pytest

from algolab import benchmark
from algolab.datasets import generate


def test_measure_isolates_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    """По трассе вызовов проверить границы таймера и разные копии входа."""
    events = []
    inputs = []
    ticks = iter(range(0, 100, 10))

    class TracedList(list[int]):
        """Список, регистрирующий копирование."""

        def copy(self) -> list[int]:
            """Отметить момент подготовки очередного входа."""
            events.append("copy")
            return super().copy()

    def clock() -> int:
        """Подменить реальное время предсказуемыми значениями."""
        events.append("clock")
        return next(ticks)

    def consume(data: list[int]) -> list[int]:
        """Испортить копию, чтобы переиспользование сразу стало заметно."""
        events.append("sort")
        assert data == [2, 1]
        inputs.append(data)
        data.clear()
        return data

    monkeypatch.setattr(benchmark, "perf_counter_ns", clock)
    source = TracedList([2, 1])
    assert benchmark.measure(consume, source) == [10] * 5
    assert source == [2, 1]
    assert len({id(data) for data in inputs}) == 5
    assert events == ["copy", "clock", "sort", "clock"] * 5


def test_report_matrix_and_medians(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверить все 30 серий, исходные данные, медиану, единицы и рост."""
    calls = []

    def measured(sort: Callable[[list[int]], list[int]], data: list[int]) -> list[int]:
        """Вернуть замеры с выбросом, чтобы отличить медиану от среднего."""
        calls.append((sort.__name__, data))
        return [v * len(data) for v in (1, 4, 3, 2, 80)]

    monkeypatch.setattr(benchmark, "measure", measured)
    report = benchmark.benchmark_report()
    assert len(calls) == 30
    assert "Seed 42" in report and "повторов 5" in report
    for kind in ("random", "sorted", "reverse", "nearly", "duplicates"):
        for n in (100, 1000, 10000):
            expected = generate(kind, n, seed=42)
            for name in ("insertion_sort", "merge_sort"):
                assert (name, expected) in calls
                assert f"| {kind} | {n} | {name} |" in report
    assert report.count("| 0.000300 | — |") == 10
    assert report.count("| 0.003000 | 10.00× |") == 10
    assert report.count("| 0.030000 | 10.00× |") == 10
