"""Transcribe audio using a local Whisper model via faster-whisper.

Audio is captured as raw PCM via sounddevice, written to a temporary WAV file,
then transcribed. The model is loaded once and reused across transcriptions.

On first run, faster-whisper downloads the selected model size from HuggingFace.
Supported sizes: tiny, tiny.en, base, base.en, small, small.en, medium, medium.en.
"""

from __future__ import annotations

import tempfile
import wave
import os

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"

#maybe we can change the cpu into gpu in the future 
#self.model = WhisperModel(model_size, device="cuda", compute_type="float16")
class Transcriber:
    def __init__(self, model_size: str = "tiny", device: str = "cpu", compute_type: str = "int8"):
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        self.sample_rate = SAMPLE_RATE

    def record(self, stop_event, status_callback=None) -> str | None:
        """Record audio until stop_event is set. Returns path to temp WAV file."""
        frames = []

        def callback(indata, frame_count, time_info, status):
            if status:
                print(f"Audio status: {status}", file=__import__("sys").stderr)
            if stop_event.is_set():
                raise sd.CallbackStop
            frames.append(indata.copy())

        try:
            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                callback=callback,
            ):
                while not stop_event.is_set():
                    sd.sleep(100)
        except sd.CallbackStop:
            pass

        if not frames:
            return None

        audio = np.concatenate(frames, axis=0)

        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        with wave.open(tmp, "wb") as wf:
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(audio.tobytes())

        return tmp.name

    def transcribe(self, audio_path: str) -> str:
        """Transcribe a WAV file to text. Returns empty string on failure."""
        try:
            segments, _ = self.model.transcribe(audio_path, beam_size=5)
            text = " ".join(seg.text.strip() for seg in segments)
            return text
        finally:
            try:
                os.unlink(audio_path)
            except OSError:
                pass
