"""Minimal always-on-top overlay showing recording status and live preview.

A small borderless translucent window positioned at the bottom-center of the
primary screen. Shows the current state (Listening / Processing / Done) and a
live transcription preview.

The window fades out and destroys itself after overlay_duration_ms once recording
is done.
"""

import platform
import tkinter as tk


class Overlay:
    def __init__(self, root: tk.Tk, overlay_duration_ms: int = 2000):
        self.root = tk.Toplevel(root)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.85)

        self.root.configure(bg="#1a1a1a")
        if platform.system() == "Windows":
            self.root.wm_attributes("-transparentcolor", "#1a1a1a")

        width, height = 420, 120
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - width) // 2
        y = screen_h - height - 60
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        self.card = tk.Frame(self.root, bg="#2a2a2a", highlightthickness=0)
        self.card.pack(fill="both", expand=True, padx=4, pady=4)

        self.status_label = tk.Label(
            self.card,
            text="🎤 Listening…",
            font=("Helvetica", 16, "bold"),
            fg="#ffffff",
            bg="#2a2a2a",
        )
        self.status_label.pack(pady=(16, 4))

        self.preview_label = tk.Label(
            self.card,
            text="",
            font=("Helvetica", 13),
            fg="#aaaaaa",
            bg="#2a2a2a",
            wraplength=380,
            justify="center",
        )
        self.preview_label.pack(pady=(0, 12))

        self._done = False
        self._overlay_duration_ms = overlay_duration_ms

    def show(self):
        self.root.deiconify()
        self.root.update()

    def set_listening(self):
        self.status_label.config(text="🎤 Listening…", fg="#ffffff")
        self.root.update()

    def set_processing(self):
        self.status_label.config(text="⏳ Processing…", fg="#f5a623")
        self.root.update()

    def set_done(self, preview: str):
        short = preview[:80] + ("…" if len(preview) > 80 else "")
        self.status_label.config(text="✓ Done", fg="#4caf50")
        self.preview_label.config(text=short)
        self.root.update()
        self._done = True

        self.root.after(self._overlay_duration_ms, self.destroy)

    def update_preview(self, text: str):
        if not self._done:
            short = text[-100:] if len(text) > 100 else text
            self.preview_label.config(text=short)
            self.root.update()

    def destroy(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def is_alive(self) -> bool:
        try:
            return bool(self.root.winfo_exists())
        except tk.TclError:
            return False
