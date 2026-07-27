# Hush

Press a hotkey, speak, and your words appear wherever your cursor is. Hush runs entirely on your machine: speech-to-text via local Whisper, with optional cleanup through a local LLM via Ollama. Nothing is sent to any server.

## Why this exists

Most dictation tools send your audio to the cloud. If you are writing something private (notes, journal entries, work documents), that is not ideal. Hush keeps everything on your device and works offline after the first model download.

## How to use

1. Press `Cmd+Shift+H` (macOS) or `Ctrl+Shift+H` (Windows/Linux)
2. An overlay appears, start speaking
3. Press the hotkey again or pause for 1.5 seconds to stop
4. The transcribed text gets pasted where your cursor is

If LLM enhancement is turned on, Hush runs the transcription through Ollama to clean up filler words and punctuation before pasting.

## Setup

```bash
pip install -r requirements.txt
python main.py
```

The first run downloads the `tiny` Whisper model (~150 MB) from HuggingFace. After that, no network is needed.

## Configuration

Edit `config.json`:

| Key | Default | What it does |
|---|---|---|
| `hotkey` | `<shift>+<cmd>+<shift>` | Keyboard shortcut to start/stop |
| `whisper_model` | `base` | Whisper model size (tiny, base, small, medium, large) |
| `enhance_with_llm` | `true` | Whether to clean up transcription with Ollama |
| `ollama_model` | `voicedictation` | Ollama model to use for enhancement |
| `ollama_host` | `http://localhost:11435` | Ollama server address |
| `stop_after_silence_sec` | `1.5` | Auto-stop after this many seconds of silence |
| `overlay_duration_ms` | `2000` | How long the recording overlay stays after stopping |

## Requirements

- Python 3.9+
- A microphone
- macOS, Windows, or Linux
- Ollama (optional, for LLM enhancement)
