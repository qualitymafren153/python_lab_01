"""Командный интерфейс пакета toolkit."""

import argparse
import sys

from toolkit.calculator import calculate
from toolkit.constants import ABSOLUTE_ZERO, LENGTH_IN_MM, MASS_IN_G
from toolkit.converter import convert
from toolkit.errors import ToolkitError


def build_parser() -> argparse.ArgumentParser:
    """Описать подкоманды, их аргументы и справку."""
    parser = argparse.ArgumentParser(
        prog="python -m toolkit",
        description="Калькулятор выражений и конвертер величин",
        add_help=False,
    )
    parser.add_argument("-h", "--help", "-help", action="help", help="показать справку")
    commands = parser.add_subparsers(dest="command", required=True, title="Команды")

    calc = commands.add_parser("calc", help="вычислить арифметическое выражение")
    calc.add_argument("expression", metavar="EXPRESSION", help='например, "2 * -3"')

    converter = commands.add_parser(
        "convert",
        help="перевести длину, массу или температуру",
        description=(
            f"Длина ({', '.join(LENGTH_IN_MM)}), масса ({', '.join(MASS_IN_G)}), "
            f"температура ({', '.join(ABSOLUTE_ZERO)})."
        ),
        allow_abbrev=False,
    )
    converter.add_argument("value", metavar="VALUE", help="числовое значение")
    converter.add_argument(
        "--from", dest="sources", action="append", metavar="UNIT", required=True
    )
    converter.add_argument(
        "--to", dest="targets", action="append", metavar="UNIT", required=True
    )
    return parser


def main() -> int:
    """Выполнить команду и вернуть код завершения для оболочки."""
    arguments = sys.argv[1:]
    if len(arguments) >= 2:
        command, value, *options = arguments
        if value.startswith("-") and not value.startswith("--") and value != "-h":
            # После «--» argparse воспринимает «-2+3» и «-1e-3» как данные.
            arguments = [command, *options, "--", value]

    parser = build_parser()
    args = parser.parse_args(arguments)
    try:
        if args.command == "calc":
            print(calculate(args.expression))
        else:
            if len(args.sources) > 1:
                parser.error("Параметр --from можно указать только один раз.")
            if len(args.targets) > 1:
                parser.error("Параметр --to можно указать только один раз.")
            print(convert(args.value, args.sources[0], args.targets[0]))
    except ToolkitError as error:
        print(f"Ошибка — {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
