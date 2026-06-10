from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path

import librosa
import torch
from transformers import AutoModelForCTC, AutoProcessor

BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_MODEL_DIR = BASE_DIR / "models" / "stt_model_testing"
MODEL_DIR = Path(os.getenv("STT_MODEL_DIR", str(DEFAULT_MODEL_DIR))).expanduser().resolve()
SAMPLE_RATE = 16000

_processor = None
_model = None
_device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def get_stt_model_path() -> Path:
    return MODEL_DIR


def is_stt_model_available() -> bool:
    required_files = [
        "model.safetensors",
        "config.json",
        "vocab.json",
        "tokenizer_config.json",
    ]

    if not MODEL_DIR.exists():
        return False

    return all((MODEL_DIR / filename).exists() for filename in required_files)


def clean_transcript(text: str) -> str:
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def load_stt_model():
    global _processor, _model

    if _processor is not None and _model is not None:
        return _processor, _model

    if not MODEL_DIR.exists():
        raise FileNotFoundError(
            f"Folder model STT tidak ditemukan: {MODEL_DIR}. "
            "Masukkan hasil training ke folder models/stt_model_testing atau atur STT_MODEL_DIR."
        )

    _processor = AutoProcessor.from_pretrained(str(MODEL_DIR))
    _model = AutoModelForCTC.from_pretrained(str(MODEL_DIR))
    _model.to(_device)
    _model.eval()

    return _processor, _model


def _safe_suffix(filename: str | None) -> str:
    if not filename:
        return ".wav"

    suffix = Path(filename).suffix.lower()
    if suffix in {".wav", ".mp3", ".m4a", ".webm", ".ogg", ".flac"}:
        return suffix

    return ".wav"


def _load_audio_array(audio_bytes: bytes, filename: str | None = None):
    if not audio_bytes:
        raise ValueError("Audio kosong. Rekam atau upload audio terlebih dahulu.")

    suffix = _safe_suffix(filename)
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_audio:
        temp_audio.write(audio_bytes)
        temp_audio_path = temp_audio.name

    try:
        speech_array, sampling_rate = librosa.load(
            temp_audio_path,
            sr=SAMPLE_RATE,
            mono=True,
        )
    finally:
        try:
            os.remove(temp_audio_path)
        except OSError:
            pass

    return speech_array, sampling_rate


def transcribe_audio(
    audio_bytes: bytes,
    filename: str | None = None,
    fallback_text: str | None = None,
) -> str:
    """
    Transkripsi audio memakai model STT lokal hasil training HuggingFace.

    Parameter:
    - audio_bytes: bytes dari st.audio_input atau st.file_uploader
    - filename: nama file audio, dipakai untuk menentukan suffix file sementara
    - fallback_text: opsional untuk kompatibilitas lama, tidak dipakai jika audio tersedia
    """
    if not audio_bytes and fallback_text:
        return clean_transcript(fallback_text)

    processor, model = load_stt_model()
    speech_array, sampling_rate = _load_audio_array(audio_bytes, filename)

    inputs = processor(
        speech_array,
        sampling_rate=sampling_rate,
        return_tensors="pt",
        padding=True,
    )

    inputs = {key: value.to(_device) for key, value in inputs.items()}

    with torch.no_grad():
        logits = model(**inputs).logits

    predicted_ids = torch.argmax(logits, dim=-1)
    transcription = processor.batch_decode(predicted_ids)[0]

    return clean_transcript(transcription)
