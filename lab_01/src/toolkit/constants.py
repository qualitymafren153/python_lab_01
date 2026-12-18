"""Шаблон токена и справочные значения для пересчёта единиц."""

import re
from decimal import Decimal

TOKEN_PATTERN = re.compile(
    r"(?P<number>[0-9]+(?:\.[0-9]*)?|\.[0-9]+)|[()+*/-]|(?P<invalid>\S)"
)

LENGTH_IN_MM = {"mm": 1, "cm": 10, "m": 1000, "km": 1_000_000}
MASS_IN_G = {"g": 1, "kg": 1000}
ABSOLUTE_ZERO = {"c": Decimal("-273.15"), "f": Decimal("-459.67"), "k": Decimal("0")}
KNOWN_UNITS = LENGTH_IN_MM.keys() | MASS_IN_G.keys() | ABSOLUTE_ZERO.keys()
