from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from services.stt_service import (
    get_stt_model_path,
    is_stt_model_available,
    transcribe_audio,
)
from services.tts_service import synthesize_speech
from services.text_normalizer import (
    calculate_simple_expression,
    symbol_to_spoken,
    text_to_symbol,
)

APP_TITLE = "Aplikasi STT & TTS Kustom"
APP_SUBTITLE = "Prototype Streamlit dengan STT lokal hasil training dan TTS placeholder"

DATASET_SENTENCES = [
    "satu tambah satu sama dengan dua",
    "satu tambah dua sama dengan tiga",
    "tiga tambah satu sama dengan empat",
    "dua tambah dua sama dengan empat",
    "lima tambah tiga sama dengan delapan",
    "sembilan tambah satu sama dengan sepuluh",
    "lima kurang dua sama dengan tiga",
    "tujuh kurang empat sama dengan tiga",
    "sepuluh kurang lima sama dengan lima",
    "tiga kali dua sama dengan enam",
    "empat kali dua sama dengan delapan",
    "lima kali dua sama dengan sepuluh",
    "delapan bagi dua sama dengan empat",
    "sembilan bagi tiga sama dengan tiga",
    "sepuluh bagi dua sama dengan lima",
    "nol satu dua tiga empat lima enam tujuh delapan sembilan",
    "satu dua tiga",
    "satu dua tiga empat lima",
    "dua empat enam delapan sepuluh",
    "sepuluh sembilan delapan tujuh enam lima",
    "seratus dua puluh tiga",
    "dua ribu dua puluh enam",
    "lima belas dua puluh tiga nol delapan sembilan",
    "satu dua tiga sayang semuanya",
    "satu dua tiga aku sayang semuanya",
    "satu dua tiga halo semuanya",
    "satu dua tiga mulai berhitung",
    "satu dua tiga mari belajar bersama",
    "ini adalah suara saya sendiri",
    "saya sedang membuat aplikasi text to speech",
    "aplikasi ini menggunakan suara kustom",
    "sistem ini dapat mengubah teks menjadi suara",
    "hasil suara akan diputar melalui aplikasi",
    "pengguna dapat memasukkan teks melalui sistem",
    "model akan menghasilkan suara berdasarkan teks",
    "hari ini saya sedang melakukan pengujian dataset",
    "dataset suara harus direkam dengan jelas",
    "rekaman dilakukan di tempat yang sunyi",
    "halo semuanya",
    "selamat datang",
    "terima kasih",
    "pengujian berhasil",
    "suara berhasil dibuat",
    "data berhasil diproses",
    "hasil ditampilkan pada layar",
    "silakan masukkan teks",
    "sistem sedang berjalan",
    "proses telah selesai",
]


def build_metadata_dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "file": [f"tts_{i:03d}.wav" for i in range(1, len(DATASET_SENTENCES) + 1)],
            "text": DATASET_SENTENCES,
        }
    )


def dataframe_to_pipe_metadata(df: pd.DataFrame) -> str:
    return "\n".join(f"{row.file}|{row.text}" for row in df.itertuples(index=False))


def get_audio_payload(recorded_audio, uploaded_audio) -> tuple[bytes | None, str | None]:
    """Ambil audio dari microphone atau uploader Streamlit."""
    if recorded_audio is not None:
        return recorded_audio.getvalue(), "recorded_audio.wav"

    if uploaded_audio is not None:
        return uploaded_audio.getvalue(), uploaded_audio.name

    return None, None


def render_header() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🎙️", layout="wide")
    st.markdown(
        """
        <style>
        .main-title {
            font-size: 2.1rem;
            font-weight: 800;
            margin-bottom: 0.25rem;
        }
        .subtitle {
            color: #666;
            font-size: 1rem;
            margin-bottom: 1.2rem;
        }
        .status-box {
            padding: 0.85rem 1rem;
            border-radius: 0.8rem;
            border: 1px solid rgba(120, 120, 120, 0.25);
            background: rgba(120, 120, 120, 0.06);
        }
        .small-note {
            color: #666;
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="main-title">🎙️ {APP_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">{APP_SUBTITLE}</div>', unsafe_allow_html=True)


def render_sidebar() -> None:
    st.sidebar.header("Status Aplikasi")

    if is_stt_model_available():
        st.sidebar.success("STT lokal: model ditemukan")
    else:
        st.sidebar.error("STT lokal: model belum ditemukan")

    st.sidebar.caption("TTS masih placeholder sampai model TTS hasil training dimasukkan.")
    st.sidebar.divider()

    st.sidebar.header("Lokasi model STT")
    st.sidebar.code(str(get_stt_model_path()), language="text")

    st.sidebar.header("File service")
    st.sidebar.code("services/stt_service.py\nservices/tts_service.py", language="text")

    st.sidebar.header("Normalizer")
    st.sidebar.code("services/text_normalizer.py", language="text")


def render_stt_tab() -> None:
    st.subheader("Speech-to-Text")
    st.caption("Input suara direkam/diunggah, lalu diproses memakai model STT lokal hasil training.")

    left, right = st.columns([1, 1])

    with left:
        st.markdown("#### 1. Masukkan audio")

        recorded_audio = None
        if hasattr(st, "audio_input"):
            recorded_audio = st.audio_input("Rekam suara dari mikrofon", sample_rate=16000)
        else:
            st.warning(
                "Versi Streamlit kamu belum mendukung st.audio_input. "
                "Gunakan upload audio atau update Streamlit."
            )

        uploaded_audio = st.file_uploader(
            "Atau upload file audio",
            type=["wav", "mp3", "m4a", "webm", "ogg"],
        )

        audio_bytes, audio_name = get_audio_payload(recorded_audio, uploaded_audio)
        if audio_bytes:
            st.audio(audio_bytes)

        st.markdown("#### 2. Proses")
        st.info(
            "Pastikan folder model ada di `models/stt_model_testing/` "
            "atau atur environment variable `STT_MODEL_DIR`."
        )
        process_stt = st.button("Proses STT", type="primary", use_container_width=True)

    with right:
        st.markdown("#### 3. Hasil")

        if process_stt:
            if not audio_bytes:
                st.warning("Silakan rekam atau upload audio terlebih dahulu.")
                raw_text = st.session_state.get("last_stt_text", "")
                symbol_text = st.session_state.get("last_symbol_text", "")
                calculated = calculate_simple_expression(symbol_text)
            elif not is_stt_model_available():
                st.error(
                    "Model STT belum ditemukan. Masukkan file hasil training ke folder "
                    "`models/stt_model_testing/`."
                )
                raw_text = st.session_state.get("last_stt_text", "")
                symbol_text = st.session_state.get("last_symbol_text", "")
                calculated = calculate_simple_expression(symbol_text)
            else:
                try:
                    with st.spinner("Memproses audio dengan model STT lokal..."):
                        raw_text = transcribe_audio(audio_bytes, filename=audio_name)

                    symbol_text = text_to_symbol(raw_text)
                    calculated = calculate_simple_expression(symbol_text)

                    st.session_state["last_stt_text"] = raw_text
                    st.session_state["last_symbol_text"] = symbol_text
                    st.success("STT berhasil diproses.")
                except Exception as exc:
                    st.error("Terjadi error saat memproses STT.")
                    st.exception(exc)
                    raw_text = st.session_state.get("last_stt_text", "")
                    symbol_text = st.session_state.get("last_symbol_text", "")
                    calculated = calculate_simple_expression(symbol_text)
        else:
            raw_text = st.session_state.get("last_stt_text", "")
            symbol_text = st.session_state.get("last_symbol_text", text_to_symbol(raw_text) if raw_text else "")
            calculated = calculate_simple_expression(symbol_text)

        st.text_area("Hasil teks STT", value=raw_text, height=100)
        st.text_area("Hasil konversi simbol", value=symbol_text, height=100)

        if calculated is not None:
            st.info(f"Hasil hitung opsional: {calculated}")

        st.markdown(
            """
            <div class="status-box">
            <b>Catatan:</b> STT sudah diarahkan ke model lokal. Jika hasil kosong/ngawur,
            cek kualitas audio, sample rate, vocab, dan kecocokan model hasil training.
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_tts_tab() -> None:
    st.subheader("Text-to-Speech")
    st.caption("Input teks/simbol diubah menjadi kalimat baca, lalu dibuat audio. Untuk sekarang audio masih placeholder.")

    left, right = st.columns([1, 1])

    with left:
        default_text = st.session_state.get("last_symbol_text", "1+1=2")
        input_text = st.text_area(
            "Masukkan teks untuk dibacakan",
            value=default_text,
            height=140,
            help="Contoh: 1+1=2 atau 123 sayang semuanya",
        )
        generate_tts = st.button("Generate Suara", type="primary", use_container_width=True)

    with right:
        spoken_text = symbol_to_spoken(input_text)
        st.text_area("Teks yang dikirim ke TTS", value=spoken_text, height=140)

        if generate_tts:
            audio_output = synthesize_speech(spoken_text)
            st.session_state["last_tts_audio"] = audio_output
            st.success("TTS placeholder berhasil dibuat.")

        audio_data = st.session_state.get("last_tts_audio")
        if audio_data:
            st.audio(audio_data, format="audio/wav")
        else:
            st.info("Klik Generate Suara untuk membuat audio placeholder.")

        st.markdown(
            """
            <div class="status-box">
            <b>Catatan:</b> bagian TTS asli nanti masuk ke <code>services/tts_service.py</code>.
            Output sekarang masih placeholder, bukan suara manusia.
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_dataset_tab() -> None:
    st.subheader("Template Dataset TTS")
    st.caption("Bagian ini membantu menyiapkan daftar kalimat dan metadata untuk rekaman suara sendiri.")

    df = build_metadata_dataframe()
    st.dataframe(df, use_container_width=True, hide_index=True)

    csv_data = df.to_csv(index=False).encode("utf-8")
    pipe_metadata = dataframe_to_pipe_metadata(df).encode("utf-8")

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "Download metadata.csv",
            data=csv_data,
            file_name="metadata.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "Download metadata_pipe.txt",
            data=pipe_metadata,
            file_name="metadata_pipe.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.markdown("#### Struktur folder dataset yang disarankan")
    st.code(
        """tts_dataset/
├── wavs/
│   ├── tts_001.wav
│   ├── tts_002.wav
│   └── tts_048.wav
└── metadata.csv""",
        language="text",
    )

    st.warning(
        "Yang harus kamu isi manual: file audio .wav hasil rekaman sendiri. "
        "Nama file audio harus sama dengan kolom file pada metadata."
    )


def render_integration_tab() -> None:
    st.subheader("Panduan Integrasi AI")

    st.markdown(
        """
        **Bagian yang sudah aktif:**
        - UI Streamlit untuk STT dan TTS.
        - Input audio dari mikrofon/upload.
        - STT memakai model lokal HuggingFace dari folder `models/stt_model_testing/`.
        - Normalisasi teks: ucapan ke simbol dan simbol ke ucapan.
        - Template dataset TTS.

        **Bagian yang masih placeholder:**
        - TTS asli di `services/tts_service.py`.
        - Audio output TTS masih placeholder, belum suara sendiri.
        """
    )

    st.markdown("#### Struktur folder model STT")
    st.code(
        """models/
└── stt_model_testing/
    ├── model.safetensors
    ├── config.json
    ├── processor_config.json / preprocessor_config.json
    ├── tokenizer_config.json
    ├── vocab.json
    └── added_tokens.json""",
        language="text",
    )

    st.markdown("#### Cara mengganti path model jika perlu")
    st.code(
        """# Windows PowerShell
$env:STT_MODEL_DIR="D:/folder_kamu/stt_model_testing"
streamlit run app.py

# CMD
set STT_MODEL_DIR=D:/folder_kamu/stt_model_testing
streamlit run app.py""",
        language="powershell",
    )

    st.info("Selama fungsi di service sama, app.py tidak perlu dibongkar lagi.")


def main() -> None:
    render_header()
    render_sidebar()

    tab_stt, tab_tts, tab_dataset, tab_integrasi = st.tabs(
        ["🎧 STT", "🗣️ TTS", "📁 Dataset", "🔌 Integrasi AI"]
    )

    with tab_stt:
        render_stt_tab()
    with tab_tts:
        render_tts_tab()
    with tab_dataset:
        render_dataset_tab()
    with tab_integrasi:
        render_integration_tab()


if __name__ == "__main__":
    main()
