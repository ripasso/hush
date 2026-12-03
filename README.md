<h1 align="center">Hush</h1>

<p align="center">
  <b>Offline push-to-talk dictation. Press a hotkey, speak, and the text is typed wherever your cursor is. Nothing leaves your machine.</b>
</p>

<p align="center">
  <a href="https://github.com/ripasso/hush/actions/workflows/ci.yml"><img src="https://github.com/ripasso/hush/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/speech-faster--whisper-6e40c9" alt="faster-whisper">
  <img src="https://img.shields.io/badge/runs-100%25%20offline-2ea44f" alt="Runs fully offline">
  <img src="https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey" alt="macOS, Windows, Linux">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license">
</p>

---

## Why

Cloud dictation sends your voice to someone else's server, and the built-in options are tied to one app or one OS. I wanted dictation that works in any text box, costs nothing, and keeps my voice on my laptop.

## What it does

1. Press **`Cmd+Shift+H`** (macOS) or **`Ctrl+Shift+H`** (Windows/Linux).
2. A small overlay appears, showing **🎤 Listening…**. Speak.
3. Press the hotkey again. The overlay shows **⏳ Processing…**, then **✓ Done** with a preview.
4. The text is pasted at your cursor, in any app.
5. Every transcription is also appended to `~/hush/history.txt`, capped at the last 500 lines.

Here's a real run of the transcription step on a 3-second clip with the default `tiny` model on an Apple Silicon laptop CPU:

```text
transcript: 'Hush turns my voice into text, fully afflying.'   0.78s
```

It heard "offline" as "afflying". That is the speed-versus-accuracy trade-off of the smallest (`tiny`) model. Setting `"model_size": "base"` or `"small"` in `config.json` fixes slips like this, at the cost of a slower transcription.

## How it works

```mermaid
flowchart LR
    K["Global hotkey<br/>(pynput listener thread)"] -->|queue| T["Tk main loop"]
    T --> O["Overlay<br/>Listening / Processing / Done"]
    T -->|start / stop| R["Recorder thread<br/>sounddevice, 16 kHz mono"]
    R --> W["temp .wav"]
    W --> F["faster-whisper<br/>(CTranslate2, int8, CPU)"]
    F --> P["Clipboard + paste keystroke"]
    F --> H["~/hush/history.txt"]
```

| Module | What it does |
|---|---|
| [`hush.py`](hush.py) | Hotkey parsing, the record and transcribe flow, and the Tk main loop |
| [`transcriber.py`](transcriber.py) | Records from the mic until told to stop, then runs Whisper on the clip |
| [`overlay.py`](overlay.py) | Always-on-top status window that fades out on its own |
| [`inserter.py`](inserter.py) | Puts text on the clipboard and sends the platform's paste shortcut |
| [`history.py`](history.py) | Appends to the history file and keeps only the last N lines |

## Engineering decisions

- **faster-whisper with int8 on the CPU.** Whisper runs locally through CTranslate2, so no GPU, account or network is needed after the first model download.
- **Tk stays on the main thread.** macOS only allows UI on the main thread, so the hotkey listener never touches the UI. It drops a message on a queue, and the Tk loop picks it up.
- **The paste goes through the clipboard.** Simulating a paste works in every app, while typing out the text character by character is slow and breaks on some input methods.

## Run locally

```bash
git clone https://github.com/ripasso/hush.git
cd hush
pip install -r requirements.txt
python3 hush.py
```

The first run downloads the Whisper model from Hugging Face. After that it works with no network.

On macOS, give your terminal **Microphone** and **Accessibility** permission (System Settings → Privacy & Security). Accessibility is needed for the global hotkey and the paste.

### Configure

Settings live in `config.json` (or `~/.hush/config.json`):

| Key | Default | Description |
|---|---|---|
| `hotkey` | `<cmd>+<shift>+h` | Toggle hotkey (`<cmd>` maps to Ctrl on Windows/Linux) |
| `model_size` | `tiny` | `tiny`, `base`, `small`, `medium` (plus `.en` variants) |
| `save_dir` | `~/hush` | Where `history.txt` is written |
| `max_history` | `500` | Lines kept in the history file |
| `overlay_duration_ms` | `2000` | How long the overlay stays after it's done |

## Next steps

- Stop automatically after a pause in speech, instead of needing a second hotkey press.
- Move transcription off the UI thread so the overlay stays animated with larger models.
- Use the Apple Silicon GPU (`device="mps"`) when it's available.

## License

[MIT](LICENSE)
