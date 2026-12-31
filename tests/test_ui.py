"""Tests for fcd.ui."""
import pytest

from fcd.ui import Color, list_records


RECORDS = [
    ["apple", "/apple", "ls"],
    ["avocado", "/avocado", ""],
    ["banana", "/banana", "ll"],
]


class TestColor:
    """Tests for the Color codes."""

    def test_codes_present(self):
        # Arrange / Act
        color = Color()
        # Assert
        assert color.bright_blue.startswith("\033")
        assert color.reset == "\033[0m"
        assert color.red and color.light_red and color.light_yellow


class TestListRecords:
    """Tests for list_records output behaviour."""

    def test_no_color_when_not_tty(self, mocker, capsys, monkeypatch):
        # Arrange
        monkeypatch.setenv("FCD_THEME", "cyan-magenta")
        mocker.patch("fcd.ui.sys.stdout.isatty", return_value=False)
        # Act
        list_records(RECORDS, use_colors=True)
        out = capsys.readouterr().out
        # Assert: no ANSI escape sequences emitted
        assert "\033" not in out
        assert "[apple] /apple" in out

    @pytest.mark.parametrize("theme, first, second", [
        (None, Color().bright_blue, Color().red),
        ("unknown", Color().bright_blue, Color().red),
        ("cyan-magenta", "\033[36m", "\033[35m"),
        ("green-yellow", "\033[32m", "\033[33m"),
        ("plain", "", ""),
    ])
    def test_listing_theme(self, theme, first, second, mocker, capsys, monkeypatch):
        if theme is None:
            monkeypatch.delenv("FCD_THEME", raising=False)
        else:
            monkeypatch.setenv("FCD_THEME", theme)
        mocker.patch("fcd.ui.sys.stdout.isatty", return_value=True)
        list_records(RECORDS + [["cherry", "/cherry", ""]])
        reset = Color().reset if first else ""
        assert capsys.readouterr().out == (
            f"{first}[apple] /apple\n"
            f"{first}[avocado] /avocado\n"
            f"{second}[banana] /banana\n"
            f"{first}[cherry] /cherry\n{reset}"
        )

    def test_filter_by_alias_prefix(self, mocker, capsys):
        # Arrange
        mocker.patch("fcd.ui.sys.stdout.isatty", return_value=False)
        # Act
        list_records(RECORDS, alias="ban", use_colors=False)
        out = capsys.readouterr().out
        # Assert
        assert "banana" in out
        assert "apple" not in out

    def test_show_cmd_includes_command(self, mocker, capsys):
        # Arrange
        mocker.patch("fcd.ui.sys.stdout.isatty", return_value=False)
        # Act
        list_records(RECORDS, show_cmd=True, use_colors=False)
        out = capsys.readouterr().out
        # Assert
        assert "/apple : ls" in out

    def test_use_colors_false_no_escapes(self, mocker, capsys, monkeypatch):
        monkeypatch.setenv("FCD_THEME", "green-yellow")
        mocker.patch("fcd.ui.sys.stdout.isatty", return_value=True)
        # Act
        list_records(RECORDS, use_colors=False)
        out = capsys.readouterr().out
        # Assert
        assert "\033" not in out
