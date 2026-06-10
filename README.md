# Aplikasi STT & TTS Kustom - Streamlit Prototype

Prototype ini dibuat untuk proyek STT dan TTS kustom suara sendiri.
Aplikasi sudah bisa dijalankan walaupun model AI STT/TTS belum tersedia.

## Status Saat Ini

Yang sudah dibuat:

- UI Streamlit untuk STT dan TTS.
- Input audio dari mikrofon atau upload file audio.
- Hasil STT dummy/placeholder.
- Konversi teks ucapan menjadi simbol.
- Konversi simbol menjadi kalimat baca untuk TTS.
- Output audio placeholder.
- Template dataset TTS.
- Struktur service agar nanti mudah diganti dengan model asli.

Yang belum ada:

- Model STT asli.
- Model TTS asli suara sendiri.
- File hasil training.
- Output audio suara manusia asli.

## Cara Menjalankan

### 1. Buka folder project

```bash
cd streamlit_stt_tts_placeholder
```

### 2. Buat virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Mac/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install requirement

```bash
pip install -r requirements.txt
```

### 4. Jalankan aplikasi

```bash
streamlit run app.py
```

## Struktur Folder

```text
streamlit_stt_tts_placeholder/
├── app.py
├── requirements.txt
├── README.md
├── services/
│   ├── __init__.py
│   ├── stt_service.py
│   ├── tts_service.py
│   └── text_normalizer.py
├── dataset_template/
│   ├── metadata.csv
│   └── metadata_pipe.txt
├── assets/
└── outputs/
```

## Fungsi File Penting

| File | Fungsi |
|---|---|
| `app.py` | Tampilan utama Streamlit |
| `services/stt_service.py` | Placeholder STT, nanti diganti model STT asli |
| `services/tts_service.py` | Placeholder TTS, nanti diganti model TTS asli |
| `services/text_normalizer.py` | Konversi teks ke simbol dan simbol ke teks baca |
| `dataset_template/metadata.csv` | Template dataset TTS |
| `dataset_template/metadata_pipe.txt` | Format metadata alternatif untuk TTS |

## Bagian yang Harus Diisi Manual

### 1. Audio dataset TTS

Kamu harus merekam suara sendiri sesuai daftar pada `dataset_template/metadata.csv`.

Contoh:

```text
tts_001.wav -> satu tambah satu sama dengan dua
tts_002.wav -> satu tambah dua sama dengan tiga
tts_003.wav -> tiga tambah satu sama dengan empat
```

Format audio yang disarankan:

```text
Format file : .wav
Channel     : mono
Sample rate : 16kHz atau 22kHz
Lingkungan  : ruangan sunyi
```

### 2. Model STT asli

Saat ini `services/stt_service.py` masih dummy.
Nanti isi fungsi ini:

```python
def transcribe_audio(audio_bytes, dummy_text=None):
    return hasil_transkripsi
```

Input harus tetap berupa `audio_bytes`.
Output harus berupa string teks.

### 3. Model TTS asli

Saat ini `services/tts_service.py` masih menghasilkan nada placeholder.
Nanti isi fungsi ini:

```python
def synthesize_speech(spoken_text):
    return audio_bytes
```

Input harus berupa teks baca.
Output harus berupa audio bytes, idealnya WAV.

## Alur Aplikasi

### STT

```text
Audio pengguna
↓
stt_service.py
↓
Teks hasil STT
↓
text_normalizer.py
↓
Output simbol
```

Contoh:

```text
satu tambah satu sama dengan dua
↓
1+1=2
```

### TTS

```text
Input teks/simbol
↓
text_normalizer.py
↓
Kalimat baca
↓
tts_service.py
↓
Audio output
```

Contoh:

```text
1+1=2
↓
satu tambah satu sama dengan dua
↓
audio output
```

## Catatan Keterbatasan

- Audio TTS saat ini bukan suara manusia, hanya nada placeholder.
- STT belum membaca audio sungguhan, masih mengembalikan teks dummy.
- Normalisasi angka masih sederhana, terutama angka panjang dibaca per digit.
- Jika ingin membaca angka besar secara natural, misalnya 2026 menjadi "dua ribu dua puluh enam", perlu ditambah fungsi normalisasi angka lanjutan.
- Untuk training TTS sebenarnya, kamu tetap perlu dataset suara sendiri.

## Rekomendasi Alur Pengerjaan Lanjut

1. Jalankan aplikasi Streamlit.
2. Uji alur STT dummy dan TTS dummy.
3. Rekam dataset TTS berdasarkan template.
4. Training/fine-tuning model TTS.
5. Ganti isi `services/tts_service.py` dengan model TTS hasil training.
6. Pilih STT siap pakai, misalnya Whisper/API STT.
7. Ganti isi `services/stt_service.py` dengan STT asli.
8. Uji aplikasi akhir.
