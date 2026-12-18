"""Проверки командной строки установленного пакета."""

import subprocess
import sys

import pytest


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """Запустить пакет тем же интерпретатором, что и pytest."""
    return subprocess.run(
        [sys.executable, "-m", "toolkit", *args],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("args", [("--help",), ("-help",), ("calc", "--help")])
def test_help(args: tuple[str, ...]) -> None:
    """Справка доступна без передачи выражения или значения."""
    result = run_cli(*args)

    assert result.returncode == 0
    assert result.stderr == ""
    assert "calc" in result.stdout
    if args == ("--help",):
        assert "convert" in result.stdout


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (("calc", "-2+3"), 1),
        (("calc", "2+3*4"), 14),
        (("convert", "1.5", "--from", "KG", "--to", "g"), 1500),
        (("convert", "-273.15", "--from", "c", "--to", "k"), 0),
        (("convert", "-1e-3", "--from", "m", "--to", "mm"), -1),
        (("convert", "2", "--to=cm", "--from=m"), 200),
    ],
)
def test_success(args: tuple[str, ...], expected: float) -> None:
    """Успешная команда выводит в stdout только числовой результат."""
    result = run_cli(*args)

    assert result.returncode == 0
    assert result.stderr == ""
    assert float(result.stdout) == pytest.approx(expected)


@pytest.mark.parametrize(
    "args",
    [
        ("calc", ""),
        ("calc", "1/0"),
        ("calc", "2*/3"),
        ("convert", "abc", "--from", "m", "--to", "km"),
        ("convert", "1", "--from", "kg", "--to", "m"),
        ("convert", "-1", "--from", "k", "--to", "c"),
        ("convert", "1", "--from", "m"),
    ],
)
def test_user_error(args: tuple[str, ...]) -> None:
    """При ошибке ввода код равен 2, а сообщение попадает в stderr."""
    result = run_cli(*args)

    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr.strip()
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize(
    ("options", "duplicate"),
    [
        (("--from", "kg", "--from", "m", "--to", "m"), "--from"),
        (("--from=xyz", "--to", "cm", "--from=m"), "--from"),
        (("--from", "m", "--to", "kg", "--to=cm"), "--to"),
        (("--to=m", "--from=m", "--to=m"), "--to"),
    ],
)
def test_duplicate_units(options: tuple[str, ...], duplicate: str) -> None:
    """Повтор параметра запрещён даже для одинаковых единиц."""
    result = run_cli("convert", "1", *options)
    assert result.returncode == 2
    assert result.stdout == ""
    assert duplicate in result.stderr
    assert "Traceback" not in result.stderr


def test_zero_denominator_after_negation() -> None:
    """CLI сообщает о делении на ноль после сложения противоположных чисел."""
    number = 10**28 + 1
    result = run_cli("calc", f"1/(-{number}+{number})")
    assert result.returncode == 2
    assert result.stdout == ""
    assert "Деление на ноль" in result.stderr
