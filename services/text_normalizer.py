"""Utility untuk normalisasi teks STT/TTS.

File ini sengaja dibuat rule-based agar bisa langsung dipakai tanpa model AI.
Nanti tetap bisa dipakai walaupun STT/TTS asli sudah disambungkan.
"""

from __future__ import annotations

import re
from typing import List

NUMBER_WORDS = {
    "nol": "0",
    "kosong": "0",
    "satu": "1",
    "dua": "2",
    "tiga": "3",
    "empat": "4",
    "lima": "5",
    "enam": "6",
    "tujuh": "7",
    "delapan": "8",
    "sembilan": "9",
    "sepuluh": "10",
}

DIGIT_WORDS = {
    "0": "nol",
    "1": "satu",
    "2": "dua",
    "3": "tiga",
    "4": "empat",
    "5": "lima",
    "6": "enam",
    "7": "tujuh",
    "8": "delapan",
    "9": "sembilan",
}

WORD_TO_OPERATOR = {
    "tambah": "+",
    "plus": "+",
    "kurang": "-",
    "minus": "-",
    "kali": "×",
    "dikali": "×",
    "bagi": ":",
    "dibagi": ":",
}

SYMBOL_TO_WORD = {
    "+": "tambah",
    "-": "kurang",
    "×": "kali",
    "x": "kali",
    "X": "kali",
    "*": "kali",
    ":": "bagi",
    "/": "bagi",
    "=": "sama dengan",
}


def clean_text(text: str) -> str:
    """Membersihkan teks agar lebih stabil diproses."""
    text = text.lower().strip()
    text = text.replace("sama-dengan", "sama dengan")
    text = text.replace("samadengan", "sama dengan")
    text = re.sub(r"[^a-z0-9+\-*/×:=\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def text_to_symbol(text: str) -> str:
    """Mengubah hasil STT berupa ucapan menjadi output simbol.

    Contoh:
    - "satu tambah satu sama dengan dua" -> "1+1=2"
    - "satu dua tiga sayang semuanya" -> "123 sayang semuanya"
    """
    text = clean_text(text)
    text = text.replace("sama dengan", " = ")
    tokens = text.split()

    parts: List[str] = []
    digit_buffer: List[str] = []

    def flush_digits() -> None:
        if digit_buffer:
            parts.append("".join(digit_buffer))
            digit_buffer.clear()

    for token in tokens:
        if token in NUMBER_WORDS:
            digit_buffer.append(NUMBER_WORDS[token])
        elif token in WORD_TO_OPERATOR:
            flush_digits()
            parts.append(WORD_TO_OPERATOR[token])
        elif token in {"+", "-", "*", "x", "X", "×", ":", "/", "="}:
            flush_digits()
            parts.append(SYMBOL_TO_WORD.get(token, token) if False else ("×" if token in {"*", "x", "X"} else ":" if token == "/" else token))
        else:
            flush_digits()
            parts.append(token)

    flush_digits()

    output = " ".join(parts)
    output = re.sub(r"\s*([+\-×:=])\s*", r"\1", output)
    output = re.sub(r"\s+", " ", output).strip()
    return output


def symbol_to_spoken(text: str) -> str:
    """Mengubah simbol/angka menjadi kalimat baca untuk TTS.

    Contoh:
    - "1+1=2" -> "satu tambah satu sama dengan dua"
    - "123 sayang semuanya" -> "satu dua tiga sayang semuanya"
    """
    text = text.strip()
    output: List[str] = []

    for char in text:
        if char.isdigit():
            output.append(f" {DIGIT_WORDS[char]} ")
        elif char in SYMBOL_TO_WORD:
            output.append(f" {SYMBOL_TO_WORD[char]} ")
        elif char.isspace():
            output.append(" ")
        else:
            output.append(char)

    spoken = "".join(output)
    spoken = re.sub(r"\s+", " ", spoken).strip()
    spoken = clean_text(spoken)
    return spoken


def calculate_simple_expression(symbol_text: str) -> str | None:
    """Menghitung ekspresi sederhana jika bentuknya valid.

    Fitur ini opsional untuk bonus. Contoh: "1+5-2" -> "4".
    Fungsi ini sengaja dibatasi agar aman, hanya menerima angka dan operator dasar.
    """
    expression = symbol_text.replace("×", "*").replace(":", "/")
    expression = expression.split("=")[0].strip()

    if not expression:
        return None
    if not re.fullmatch(r"[0-9+\-*/().\s]+", expression):
        return None

    try:
        result = eval(expression, {"__builtins__": {}}, {})  # input sudah dibatasi regex
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return str(result)
    except Exception:
        return None
