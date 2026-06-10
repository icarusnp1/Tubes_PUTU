"""Service STT.

Versi awal masih placeholder. Nanti isi fungsi transcribe_audio()
bisa diganti dengan Whisper, Wav2Vec2, API STT, atau model lain.
"""

from __future__ import annotations

from typing import Optional

DUMMY_TRANSCRIPTS = [
    "satu tambah satu sama dengan dua",
    "satu tambah dua sama dengan tiga",
    "tiga tambah satu sama dengan empat",
    "satu dua tiga sayang semuanya",
    "lima kurang dua sama dengan tiga",
]


def transcribe_audio(audio_bytes: Optional[bytes], dummy_text: str | None = None) -> str:
    """Mengubah audio menjadi teks.

    Parameter audio_bytes sudah disiapkan agar nanti bisa dikirim ke model STT asli.
    Untuk saat ini fungsi mengembalikan teks dummy.
    """
    if dummy_text and dummy_text.strip():
        return dummy_text.strip().lower()

    # Placeholder tetap mengembalikan contoh yang konsisten untuk demo.
    return DUMMY_TRANSCRIPTS[0]


# Contoh integrasi nanti:
# def transcribe_audio(audio_bytes: bytes, dummy_text: str | None = None) -> str:
#     import whisper
#     model = whisper.load_model("base")
#     result = model.transcribe(audio_path_or_temp_file, language="id")
#     return result["text"]
