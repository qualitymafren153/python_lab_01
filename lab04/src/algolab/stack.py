"""Стек на основе динамического массива Python."""


class Stack[T]:
    """Стек LIFO. Для пустого стека pop и peek поднимают IndexError."""

    def __init__(self) -> None:
        """Создать пустой стек."""
        self._items: list[T] = []

    def push(self, item: T) -> None:
        """Положить элемент на вершину."""
        self._items.append(item)

    def pop(self) -> T:
        """Снять и вернуть вершину или поднять IndexError."""
        if not self._items:
            raise IndexError("Нельзя извлечь элемент из пустого стека")
        return self._items.pop()

    def peek(self) -> T:
        """Вернуть вершину без удаления или поднять IndexError."""
        if not self._items:
            raise IndexError("У пустого стека нет вершины")
        return self._items[-1]

    def __len__(self) -> int:
        """Вернуть число элементов. В пустом стеке bool тоже ложен."""
        return len(self._items)
