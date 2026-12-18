"""Тесты точки входа без долгого запуска полного эксперимента."""

import sys

import pytest

from algolab import cli


def test_demo(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """По умолчанию CLI демонстрирует результаты всех операций."""
    monkeypatch.setattr(sys, "argv", ["algolab"])
    cli.main()
    output = capsys.readouterr()
    assert not output.err
    assert "цикл и рекурсия: 6 6" in output.out
    assert "Вставки: [-2, 0, 3, 4, 4]" in output.out
    assert "Слияние: [-2, 0, 3, 4, 4]" in output.out
    assert "По модулю: [0, -2, 3, 4, 4]" in output.out
    assert "Третий по возрастанию: 3" in output.out
    assert "Порядок извлечения: [3, 0, 4, -2, 4]" in output.out


def test_benchmark_flag(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Вывод замеров не смешивается с демонстрацией."""
    monkeypatch.setattr(sys, "argv", ["algolab", "--benchmark"])
    monkeypatch.setattr(cli, "benchmark_report", lambda: "# Таблица")
    cli.main()
    assert capsys.readouterr().out == "# Таблица\n"


def test_invalid_option(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Неизвестный параметр приводит к ошибке argparse."""
    monkeypatch.setattr(sys, "argv", ["algolab", "--wrong"])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 2
    assert "--wrong" in capsys.readouterr().err
