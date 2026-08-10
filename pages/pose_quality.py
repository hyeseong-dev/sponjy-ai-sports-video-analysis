import pandas as pd
import streamlit as st

from src.legacy import pose, sample_dir
from src.ui import APP_DIR, new_job, page_header, save_upload

svc = pose()
MODELS = APP_DIR / "models"; MODELS.mkdir(exist_ok=True)

@st.cache_resource(show_spinner="공개 포즈 모델을 준비하는 중입니다...")
def load_model(name: str):
    from ultralytics import YOLO
    return YOLO(str(MODELS / name))

page_header("PROJECT 01", "선수 포즈 검출 품질 평가", "초광각 영상에서 전체 화면과 좌·중앙·우 3분할 추론을 같은 프레임으로 비교합니다.")
mode = st.radio("입력", ["제공 샘플", "MP4 업로드"], horizontal=True)
samples = sorted(sample_dir("01_pose_detection", "data/videos").glob("*.mp4"))
selected = st.selectbox("샘플 영상", [p.name for p in samples], disabled=mode != "제공 샘플")
upload = st.file_uploader("MP4 파일", type=["mp4"], disabled=mode != "MP4 업로드")

with st.expander("추론 설정"):
    model_name = st.selectbox("모델", ["yolo11n-pose.pt", "yolo11s-pose.pt"])
    confidence = st.slider("인물 신뢰도", 0.05, 0.90, 0.25, 0.05)
    kp_threshold = st.slider("관절점 신뢰도", 0.05, 0.90, 0.25, 0.05)
    frame_stride = st.number_input("프레임 간격", 1, 120, 15)
    max_frames = st.number_input("최대 분석 프레임", 1, 300, 30)
    overlap = st.slider("분할 겹침 비율", 0.0, 0.4, 0.1, 0.05)

if st.button("전체·3분할 분석", type="primary"):
    try:
        job = new_job("pose")
        if mode == "제공 샘플": source = next(path for path in samples if path.name == selected)
        else:
            if upload is None: raise svc.PoseProcessingError("MP4 파일을 업로드해 주세요.")
            source = save_upload(upload, job / "source.mp4")
        with st.spinner("포즈 추론을 실행하고 있습니다."):
            result = svc.evaluate_video(load_model(model_name), source, job, frame_stride=int(frame_stride), max_analyzed_frames=int(max_frames), confidence=confidence, keypoint_threshold=kp_threshold, overlap_ratio=overlap)
        st.session_state.pose_result = result
    except Exception as exc:
        st.error(str(exc))

result = st.session_state.get("pose_result")
if result:
    rows = pd.DataFrame([result.whole.to_dict(), result.split.to_dict()])
    c1, c2, c3 = st.columns(3)
    c1.metric("분석 프레임", result.whole.analyzed_frames)
    c2.metric("전체 검출", result.whole.detections)
    c3.metric("3분할 검출", result.split.detections)
    video_tab, table_tab, download_tab = st.tabs(["비교 영상", "비교표", "다운로드"])
    with video_tab: st.video(str(result.output_video))
    with table_tab: st.dataframe(rows, hide_index=True, use_container_width=True)
    with download_tab:
        st.download_button("관절점 CSV", result.csv_path.read_bytes(), "pose_detections.csv", "text/csv")
        st.download_button("비교표 CSV", result.summary_csv_path.read_bytes(), "pose_summary.csv", "text/csv")
        st.download_button("비교 영상", result.output_video.read_bytes(), "pose_comparison.mp4", "video/mp4")

st.warning("검출 수와 모델 신뢰도는 정답 정확도가 아닙니다. 표본 프레임을 사람이 함께 검토해야 합니다.")
