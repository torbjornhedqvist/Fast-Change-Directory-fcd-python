"""User-interface helpers for Fast Change Directory (fcd).

Copyright (C) Torbjorn Hedqvist - All Rights Reserved
You may use, distribute and modify this code under the
terms of the MIT license. See LICENSE file in the project
root for full license information.

Owns terminal colours and the record-listing presentation. Interactive input is
delegated to the selector strategy (see :mod:`fcd.selectors`).
"""
import logging
import os
import sys

logger = logging.getLogger(__name__)


class Color:
    """ANSI colour codes used in terminal output."""

    def __init__(self) -> None:
        self._bright_blue = "\033[38;5;39m"
        self._red = "\033[31m"
        self._light_red = "\033[91m"
        self._light_yellow = "\033[93m"
        self._reset = "\033[0m"

    @property
    def bright_blue(self) -> str:
        """ANSI code for bright blue (256-colour, matches ls dir colour)."""
        return self._bright_blue

    @property
    def red(self) -> str:
        """ANSI code for red."""
        return self._red

    @property
    def light_red(self) -> str:
        """ANSI code for light red."""
        return self._light_red

    @property
    def light_yellow(self) -> str:
        """ANSI code for light yellow."""
        return self._light_yellow

    @property
    def reset(self) -> str:
        """ANSI code to reset to the default colour."""
        return self._reset

    @property
    def listing_colors(self) -> tuple[str, str]:
        """Alternating alias colours, falling back to the original pair."""
        themes = {
            "cyan-magenta": ("\033[36m", "\033[35m"),
            "green-yellow": ("\033[32m", "\033[33m"),
            "plain": ("", ""),
        }
        return themes.get(os.getenv("FCD_THEME", ""), (self.bright_blue, self.red))


def _should_use_colors(explicit: bool) -> bool:
    """Decide whether colours should be emitted.

    Colours are suppressed when stdout is not a TTY (e.g. piped output), even if
    the caller requested them.

    Args:
        explicit: The caller's requested colour preference.

    Returns:
        True if colours should actually be emitted.
    """
    if not explicit:
        return False
    return sys.stdout.isatty()


def list_records(records: list, alias: str = "", show_cmd: bool = False,
                 use_colors: bool = True, color: Color | None = None) -> None:
    """Print alias/directory records to the console.

    The FCD_THEME colours alternate whenever the first character of the alias
    changes. The default pair is bright blue and red.

    Args:
        records: A list of ``[alias, directory, command]`` lists.
        alias: Only records whose alias starts with this string are printed.
        show_cmd: When True the associated command is also printed.
        use_colors: When True (and stdout is a TTY) alternating colours are used.
        color: Optional :class:`Color` instance; created if not supplied.
    """
    logger.debug("Enter")
    color = color or Color()
    current_color, other_color = (
        color.listing_colors if _should_use_colors(use_colors) else ("", "")
    )

    first_char = ""
    for record in records:
        if not record[0].startswith(first_char):
            current_color, other_color = other_color, current_color
        first_char = record[0][0]

        if record[0].startswith(alias):
            if show_cmd:
                print(f"{current_color}[{record[0]}] {record[1]} : {record[2]}")
            else:
                print(f"{current_color}[{record[0]}] {record[1]}")
    if current_color:
        print(color.reset, end="")
    logger.debug("Exit")
