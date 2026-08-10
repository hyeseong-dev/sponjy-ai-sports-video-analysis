from pathlib import Path

import streamlit as st

from src.legacy import clip_modules, sample_dir
from src.ui import new_job, page_header, save_upload

video, thumbnail, ai = clip_modules()
page_header("PROJECT 04", "자동 숏클립·썸네일 생성", "영상의 1~15초 구간을 MP4로 만들고 서로 다른 시점의 대표 프레임 세 장을 생성합니다.")

mode = st.radio("입력", ["제공 샘플", "MP4 업로드"], horizontal=True)
samples = sorted(sample_dir("04_clip_thumbnail", "data/source_videos").glob("*.mp4"))
selected = st.selectbox("샘플 영상", [p.name for p in samples], disabled=mode != "제공 샘플")
upload = st.file_uploader("MP4 파일", type=["mp4"], disabled=mode != "MP4 업로드")
start_text = st.text_input("시작 시간", "00:00:00")
end_text = st.text_input("종료 시간", "00:00:10")
scene = st.text_area("장면 설명(선택)", placeholder="예: 골문 앞에서 빠르게 전개된 공격 장면")

if st.button("클립과 썸네일 생성", type="primary"):
    job = None
    try:
        job = new_job("clip")
        if mode == "제공 샘플":
            source = next(path for path in samples if path.name == selected)
        else:
            if upload is None: raise video.VideoProcessingError("MP4 파일을 업로드해 주세요.")
            source = save_upload(upload, job / "source.mp4")
        start = video.parse_timestamp(start_text); end = video.parse_timestamp(end_text)
        clip = video.generate_clip(source, job / "clip.mp4", start, end)
        thumbs = thumbnail.generate_thumbnail_candidates(clip, job / "thumbnails")
        st.session_state.clip_result = (clip, thumbs)
    except Exception as exc:
        st.error(str(exc))

result = st.session_state.get("clip_result")
if result:
    clip, thumbs = result
    st.video(str(clip))
    for col, candidate in zip(st.columns(3), thumbs):
        with col:
            st.image(str(candidate.path), caption=f"{candidate.label} · 선명도 {candidate.sharpness:.1f}")
            st.download_button(f"{candidate.label} 다운로드", candidate.path.read_bytes(), candidate.path.name, "image/jpeg")
    st.download_button("MP4 다운로드", clip.read_bytes(), "clip.mp4", "video/mp4")
    if st.button("AI 제목·설명 생성", disabled=not scene.strip()):
        try: st.session_state.clip_copy = ai.generate_clip_copy(scene)
        except Exception as exc: st.error(str(exc))
    if st.session_state.get("clip_copy"): st.text_area("생성 문구", st.session_state.clip_copy, height=120)

st.caption("OpenAI에는 영상이 아니라 사용자가 작성한 장면 설명만 전달합니다.")
