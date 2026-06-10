"""Service TTS.

Versi awal menghasilkan audio placeholder berupa nada beep singkat.
Nanti fungsi synthesize_speech() bisa diganti dengan model TTS hasil training.
"""

from __future__ import annotations

import io
import math
import wave


def _generate_placeholder_wav(duration_sec: float = 0.7, freq: float = 440.0, sample_rate: int = 16000) -> bytes:
    """Membuat WAV sederhana sebagai audio placeholder."""
    buffer = io.BytesIO()
    amplitude = 16000
    n_samples = int(duration_sec * sample_rate)

    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for i in range(n_samples):
            value = int(amplitude * math.sin(2 * math.pi * freq * i / sample_rate))
            wav_file.writeframesraw(value.to_bytes(2, byteorder="little", signed=True))

    return buffer.getvalue()


def synthesize_speech(spoken_text: str) -> bytes:
    """Mengubah teks baca menjadi audio.

    Untuk sekarang, output adalah audio placeholder.
    Nanti ganti isi fungsi ini dengan model TTS asli.
    """
    return _generate_placeholder_wav()


# Contoh integrasi nanti:
# def synthesize_speech(spoken_text: str) -> bytes:
#     output_path = run_your_tts_model(spoken_text)
#     return Path(output_path).read_bytes()
