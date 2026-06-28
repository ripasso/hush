"""Insert text at cursor via clipboard and paste keystroke.

Uses pyperclip to set clipboard content, then simulates the paste shortcut
for the current OS (Ctrl+V on Linux/Windows, Cmd+V on macOS).
"""

import sys
import time
import platform

import pyperclip
from pynput.keyboard import Key, Controller as KeyboardController


def _paste_shortcut():
    """Return the pynput modifier key for paste based on the current platform."""
    system = platform.system()
    if system == "Darwin":
        return Key.cmd
    return Key.ctrl


def at_cursor(text: str) -> None:
    """Insert text at the current cursor position by pasting."""
    pyperclip.copy(text)

    time.sleep(0.05)

    keyboard = KeyboardController()
    modifier = _paste_shortcut()

    with keyboard.pressed(modifier):
        keyboard.press("v")
        keyboard.release("v")
