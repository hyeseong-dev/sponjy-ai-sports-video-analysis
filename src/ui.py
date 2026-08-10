from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path

import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = APP_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def apply_theme() -> None:
    theme = APP_DIR / "assets/theme.css"
    if theme.exists():
        st.markdown(f"<style>{theme.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def page_header(kicker: str, title: str, description: str) -> None:
    st.caption(kicker)
    st.title(title)
    st.write(description)


def new_job(prefix: str) -> Path:
    path = OUTPUT_DIR / f"{prefix}_{uuid.uuid4().hex[:12]}"
    path.mkdir(parents=True, exist_ok=False)
    return path


def save_upload(upload, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(upload.getbuffer())
    return destination


def sidebar_status() -> None:
    with st.sidebar:
        st.markdown("### 실행 설정")
        api_ready = bool(os.getenv("OPENAI_API_KEY"))
        st.write("OpenAI API", "사용 가능" if api_ready else "선택 기능 비활성")
        st.caption(f"모델: {os.getenv('OPENAI_MODEL', 'gpt-5-mini')}")
        ffmpeg_ready = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
        st.write("FFmpeg", "사용 가능" if ffmpeg_ready else "설치 필요")
        st.caption("영상·이미지는 로컬에서 처리하며 OpenAI로 전송하지 않습니다.")
