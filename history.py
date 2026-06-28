"""Save and rotate transcriptions locally."""

import os
from datetime import datetime


def save(transcription: str, save_dir: str, max_history: int = 500) -> str:
    os.makedirs(save_dir, exist_ok=True)
    path = os.path.join(save_dir, "history.txt")

    lines = []
    if os.path.exists(path):
        with open(path, "r") as f:
            lines = f.readlines()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] {transcription}\n"
    lines.append(entry)

    if len(lines) > max_history:
        lines = lines[-max_history:]

    with open(path, "w") as f:
        f.writelines(lines)

    return path
