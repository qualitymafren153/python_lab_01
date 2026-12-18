"""Проверка контракта стека исключительно через его открытые операции."""

import pytest

from algolab.stack import Stack


def test_lifo_and_size() -> None:
    """После каждого извлечения восстановить предыдущую вершину и размер."""
    stack = Stack[int]()
    assert not stack and len(stack) == 0
    stack.push(4)
    stack.push(0)
    assert stack and len(stack) == 2
    assert stack.peek() == 0
    assert stack.peek() == 0
    assert len(stack) == 2
    assert stack.pop() == 0
    assert len(stack) == 1
    assert stack.peek() == stack.pop() == 4
    assert not stack and len(stack) == 0


def test_empty_and_reuse() -> None:
    """Обе ошибки пустого стека оставляют его пригодным для записи."""
    stack = Stack[str]()
    with pytest.raises(IndexError):
        stack.peek()
    with pytest.raises(IndexError):
        stack.pop()
    assert not stack
    stack.push("a")
    assert stack.pop() == "a"


def test_independent_stacks_and_duplicates() -> None:
    """Стеки независимы, повторные ссылки на объект извлекаются по одной."""
    first = Stack[list[int]]()
    second = Stack[list[int]]()
    item = [1]
    first.push(item)
    first.push(item)
    assert not second
    assert first.pop() is item
    assert first and first.pop() is item
    assert not first
