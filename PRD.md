# Hush — PRD (MVP)

## Vision

Hush lets you speak instead of type — anywhere on your computer. It runs a local LLM for speech-to-text so nothing leaves your machine. Think of it as "dictation that actually works, privately."

## MVP User Flow

1. User presses a global hotkey (e.g. `Cmd+Shift+H`).
2. A minimal overlay appears (status indicator only — "Listening…").
3. User speaks. Audio is captured, streamed to a local LLM, transcribed in real time.
4. User presses the hotkey again (or stops speaking for N seconds) to end.
5. Text is inserted directly at the cursor — whatever app, whatever text field.
6. The last N transcriptions are auto-saved locally for recovery.

## MVP Features

### 1. Global Hotkey
- Default: `Cmd+Shift+H` (macOS) / `Ctrl+Shift+H` (Windows/Linux).
- Configurable via a simple JSON config file (no settings UI in MVP).
- Toggle: same hotkey starts and stops recording.

### 2. Cursor Insertion
- On stop, the transcribed text is pasted wherever the cursor currently is.
- Uses OS-level paste simulation (`xdotool` on Linux, `osascript` on macOS, `SendInput` on Windows).
- No text box inside Hush — the whole point is that text lands in your existing apps.

### 3. Transcription Engine
- Uses a local model (whisper.cpp or faster-whisper) running on-device.
- No cloud APIs. No network required.
- Small model by default for speed (e.g. whisper `tiny` or `base`).

### 4. Saving
- Every transcription is appended to `~/hush/history.txt` with a timestamp.
- Keeps the last 500 entries; rotates automatically.
- Plain text, human-readable, easy to grep.

### 5. Minimal Frontend
- A tiny translucent overlay that appears during recording only.
- Shows: mic status (listening / processing / done) + a live transcription preview.
- Fades out 2 seconds after transcription completes.
- No settings UI, no history browser, no model picker — just the overlay.

## Explicitly Out of Scope (MVP)

- Model selection / downloading (bundle one small model)
- Speaker diarization / multi-speaker
- Punctuation / formatting post-processing
- History UI or search
- Editing / correcting transcriptions
- System tray icon (background process only)
- Installer / packaging
- Any cloud features whatsoever

## Technical Approach

| Layer | Choice | Why |
|-------|--------|-----|
| Audio capture | OS-native mic input (PyAudio / cpal) | Simple, cross-platform |
| Transcription | whisper.cpp via Python bindings | Fast, local, well-tested |
| App framework | Python + tiny Tkinter overlay | Zero frontend deps, runs anywhere |
| Hotkey | pynput (global keyboard listener) | Simple cross-platform hotkey |
| Cursor insert | pyautogui / xdotool | Emulates paste at cursor |
| Persistence | Plain text append to `~/hush/` | No database, no config headaches |

## Project Structure

```
hush/
├── hush.py              # Entry point: hotkey listener + orchestrator
├── overlay.py           # Tkinter minimal overlay window
├── transcriber.py       # whisper.cpp wrapper
├── inserter.py          # Cursor insertion (OS-appropriate)
├── history.py           # Save/rotate transcriptions
├── config.json          # Hotkey, model path, save dir
├── README.md
├── PRD.md
└── .gitignore
```

## Config (`config.json`)

```json
{
  "hotkey": "cmd+shift+h",
  "model_path": "./models/ggml-tiny.bin",
  "save_dir": "~/hush",
  "max_history": 500,
  "stop_after_silence_sec": 2.0
}
```

## Success Criteria

- From hotkey press to "listening" in under 500ms.
- Transcription latency under 2x real-time on a MacBook Air or equivalent.
- Text lands in any text field (browser, terminal, editor, messaging app).
- Works fully offline.
- Overlay is unobtrusive and disappears quickly.
