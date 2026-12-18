"""Демонстрация пакета и запуск полного эксперимента."""

from argparse import ArgumentParser

from .benchmark import benchmark_report
from .gcd import gcd_iterative, gcd_recursive
from .sorting import insertion_sort, merge_sort, quickselect
from .stack import Stack


def main() -> None:
    """Вывести пример работы или таблицу для сравнения сортировок."""
    parser = ArgumentParser(description="ЛР 4. Алгоритмы и стек")
    parser.add_argument(
        "--benchmark", action="store_true", help="вывести отчёт Markdown"
    )
    args = parser.parse_args()
    if args.benchmark:
        print(benchmark_report())
        return

    data = [4, -2, 4, 0, 3]
    print("НОД(48, 18), цикл и рекурсия:", gcd_iterative(48, 18), gcd_recursive(48, 18))
    print("Вход:", data)
    print("Вставки:", insertion_sort(data))
    print("Слияние:", merge_sort(data))
    print("По модулю:", merge_sort(data, key=abs))
    print("Третий по возрастанию:", quickselect(data, 3))
    stack = Stack[int]()
    for value in data:
        stack.push(value)
    print("Стек, вершина и размер:", stack.peek(), len(stack))
    print("Порядок извлечения:", [stack.pop() for _ in range(len(stack))])
