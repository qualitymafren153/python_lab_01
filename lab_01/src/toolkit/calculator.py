"""Разбор выражения и вычисление в обратной польской записи."""

from decimal import ROUND_HALF_EVEN, Decimal, localcontext

from toolkit.constants import TOKEN_PATTERN
from toolkit.errors import CalculationError

type Token = Decimal | str


def tokenize(expression: str) -> list[Token]:
    """Выделить числа, знаки операций и скобки с проверкой символов."""
    tokens: list[Token] = []
    for match in TOKEN_PATTERN.finditer(expression):
        text = match.group()
        if match.lastgroup == "invalid":
            raise CalculationError(
                f"Недопустимый символ {text!r} в позиции {match.start() + 1}."
            )
        tokens.append(Decimal(text) if match.lastgroup == "number" else text)
    return tokens


class _Parser:
    """Рекурсивный спуск с одним текущим токеном и общим списком результата."""

    def __init__(self, tokens: list[Token]) -> None:
        """Установить указатель на первый токен."""
        self.tokens = iter(tokens)
        self.current = next(self.tokens, None)
        self.output: list[Token] = []

    def _take(self) -> Token:
        """Вернуть текущий токен и перейти к следующему."""
        if self.current is None:
            raise CalculationError("Пропущен операнд в конце выражения.")
        token = self.current
        self.current = next(self.tokens, None)
        return token

    def _factor(self) -> None:
        """Разобрать число или скобки с одним необязательным знаком."""
        sign = self._take() if self.current in ("+", "-") else None
        token = self._take()
        if isinstance(token, Decimal):
            self.output.append(token)
        elif token == "(":
            self._expression()
            if self.current != ")":
                raise CalculationError("Ожидалась закрывающая скобка.")
            self._take()
        else:
            raise CalculationError(f"Вместо {token!r} ожидалось число или «(».")
        if sign == "-":
            self.output.append("neg")

    def _term(self) -> None:
        """Записать умножения и деления слева направо."""
        self._factor()
        while self.current in ("*", "/"):
            operator = self._take()
            self._factor()
            self.output.append(operator)

    def _expression(self) -> None:
        """Записать сложения и вычитания после разбора их операндов."""
        self._term()
        while self.current in ("+", "-"):
            operator = self._take()
            self._term()
            self.output.append(operator)

    def validate(self) -> list[Token]:
        """Проверить выражение целиком и вернуть обратную польскую запись."""
        if self.current is None:
            raise CalculationError("Пустое выражение.")
        try:
            self._expression()
        except RecursionError as error:
            raise CalculationError("Слишком глубокая вложенность скобок.") from error
        if self.current == ")":
            raise CalculationError("Лишняя закрывающая скобка.")
        if self.current is not None:
            raise CalculationError(f"Перед «{self.current}» пропущен оператор.")
        return self.output


def _evaluate_rpn(tokens: list[Token]) -> Decimal:
    """Вычислить проверенную запись, снимая со стека правый операнд первым."""
    stack: list[Decimal] = []
    for token in tokens:
        if isinstance(token, Decimal):
            stack.append(token)
        elif token == "neg":
            stack.append(stack.pop().copy_negate())
        else:
            right = stack.pop()
            left = stack.pop()
            if token == "+":
                stack.append(left + right)
            elif token == "-":
                stack.append(left - right)
            elif token == "*":
                stack.append(left * right)
            elif token == "/":
                if right == 0:
                    raise CalculationError("Деление на ноль.")
                stack.append(left / right)
    return stack.pop()


def calculate(expression: str) -> Decimal:
    """Вычислить выражение с точностью операций до 28 значащих цифр."""
    tokens = tokenize(expression)
    rpn = _Parser(tokens).validate()
    with localcontext(prec=28, rounding=ROUND_HALF_EVEN):
        return _evaluate_rpn(rpn)
