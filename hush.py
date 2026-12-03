#!/usr/bin/env python3
"""Hush — Local speech-to-text. Press the hotkey, speak, and text lands at your cursor."""

import json
import os
import platform
import queue
import sys
import threading
import tkinter as tk
from pathlib import Path

from pynput import keyboard
from pynput.keyboard import Key, KeyCode

from overlay import Overlay
from transcriber import Transcriber
from inserter import at_cursor as paste_at_cursor
from history import save


def load_config() -> dict:
    config_paths = [
        Path(__file__).resolve().parent / "config.json",
        Path.home() / ".hush" / "config.json",
    ]
    for p in config_paths:
        if p.exists():
            with open(p) as f:
                return json.load(f)
    print("No config.json found. Using defaults.", file=sys.stderr)
    return {
        "hotkey": "<cmd>+<shift>+h",
        "model_size": "tiny",
        "save_dir": str(Path.home() / "hush"),
        "max_history": 500,
        "overlay_duration_ms": 2000,
    }


def parse_hotkey(hotkey_str: str) -> tuple:
    """Parse a hotkey string like '<cmd>+<shift>+h' into pynput key combo."""
    parts = [p.strip().lower() for p in hotkey_str.split("+")]
    modifiers = set()
    key_char = None

    for p in parts:
        if p in ("<cmd>", "<ctrl>", "cmd", "ctrl"):
            modifiers.add(Key.cmd if platform.system() == "Darwin" else Key.ctrl)
        elif p in ("<shift>", "shift"):
            modifiers.add(Key.shift)
        elif p in ("<alt>", "alt"):
            modifiers.add(Key.alt)
        elif p in ("<opt>", "opt"):
            modifiers.add(Key.alt)
        else:
            key_char = p.strip("<>")

    return modifiers, key_char


class Hush:
    def __init__(self, config: dict):
        self.config = config
        self.recording = False
        self.overlay = None
        self.transcriber = Transcriber(model_size=config.get("model_size", "tiny"))
        self.save_dir = os.path.expanduser(config.get("save_dir", "~/hush"))
        self.max_history = config.get("max_history", 500)
        self.overlay_duration = config.get("overlay_duration_ms", 2000)

        modifiers, key_char = parse_hotkey(config["hotkey"])
        self.modifiers = modifiers
        self.key_char = key_char

        self._modifiers_pressed = set()
        # Tk has to run on the main thread (macOS enforces this), so the hotkey
        # listener thread only posts to this queue and the Tk loop acts on it.
        self.root = tk.Tk()
        self.root.withdraw()
        self._events = queue.Queue()
        self._stop_event = None
        self._recorder = None
        self._audio_path = None

    def on_press(self, key):
        if key in self.modifiers:
            self._modifiers_pressed.add(key)
        elif self._key_matches(key):
            if self._modifiers_pressed >= self.modifiers:
                self._events.put("toggle")

    def on_release(self, key):
        if key in self.modifiers:
            self._modifiers_pressed.discard(key)

    def _key_matches(self, key) -> bool:
        if hasattr(key, "char") and key.char:
            return key.char.lower() == self.key_char.strip("<>")
        if isinstance(key, KeyCode) and key.vk:
            try:
                return chr(key.vk).lower() == self.key_char.strip("<>")
            except (ValueError, OverflowError):
                pass
        if isinstance(key, Key) and key.name:
            return key.name.lower() == self.key_char.strip("<>")
        return False

    def _poll(self):
        while not self._events.empty():
            self._events.get()
            if self.recording:
                self._stop_recording()
            else:
                self._start_recording()
        self.root.after(50, self._poll)

    def _record(self):
        self._audio_path = self.transcriber.record(self._stop_event)

    def _start_recording(self):
        self.recording = True
        self.overlay = Overlay(self.root, overlay_duration_ms=self.overlay_duration)
        self.overlay.show()
        self.overlay.set_listening()

        self._stop_event = threading.Event()
        self._audio_path = None
        self._recorder = threading.Thread(target=self._record, daemon=True)
        self._recorder.start()

    def _stop_recording(self):
        self.recording = False
        if self.overlay and self.overlay.is_alive():
            self.overlay.set_processing()

        self._stop_event.set()
        self._recorder.join()
        if self._audio_path is None:
            if self.overlay and self.overlay.is_alive():
                self.overlay.destroy()
            return

        # ponytail: transcribes on the UI thread, so the overlay freezes for the
        # second or two Whisper takes; move to a worker if larger models are used.
        text = self.transcriber.transcribe(self._audio_path).strip()

        if not text:
            if self.overlay and self.overlay.is_alive():
                self.overlay.status_label.config(text="✗ No speech detected", fg="#ff5252")
                self.overlay.root.after(self.overlay_duration, self.overlay.destroy)
            return

        paste_at_cursor(text)
        save(text, self.save_dir, self.max_history)

        if self.overlay and self.overlay.is_alive():
            self.overlay.set_done(text)

    def run(self):
        print(f"Hush is running. Press {self.config['hotkey']} to start/stop dictation.")
        print("Press Ctrl+C to quit.")

        listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        listener.start()
        self.root.after(50, self._poll)

        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("\nShutting down.")
        finally:
            listener.stop()


def main():
    config = load_config()
    app = Hush(config)
    app.run()


if __name__ == "__main__":
    main()
