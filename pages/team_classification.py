import cv2
import streamlit as st

from src.legacy import sample_dir, team
from src.ui import page_header

svc = team()
page_header("PROJECT 02", "유니폼 기반 팀 자동 분류", "선수 크롭 이미지의 대표색을 분석해 재현 가능한 TEAM_A·TEAM_B 군집을 만듭니다.")

mode = st.radio("입력", ["제공 샘플", "이미지 업로드"], horizontal=True)
uploads = st.file_uploader("JPG·PNG 이미지 2장 이상", type=["jpg", "jpeg", "png"], accept_multiple_files=True, disabled=mode != "이미지 업로드")
review_threshold = st.slider("검토 신뢰도 기준", 0.05, 0.60, 0.28, 0.01)

if st.button("팀 분류 실행", type="primary"):
    try:
        if mode == "제공 샘플":
            paths = sorted(sample_dir("02_uniform_team_classification", "data/player_images").glob("*.jpg"))
            features = [svc.load_image_path(path) for path in paths]
        else:
            if len(uploads) < 2:
                raise svc.ClassificationError("이미지를 2장 이상 업로드해 주세요.")
            features = [svc.load_image_bytes(item.name, item.getvalue()) for item in uploads]
        st.session_state.team_result = svc.classify_features(features, review_threshold=review_threshold)
    except Exception as exc:
        st.error(str(exc))

result = st.session_state.get("team_result")
if result:
    data = result.to_dataframe()
    a, b, review = st.columns(3)
    a.metric("TEAM_A", int((data.team == "TEAM_A").sum()))
    b.metric("TEAM_B", int((data.team == "TEAM_B").sum()))
    review.metric("검토 필요", int(data.review_required.sum()))
    st.dataframe(data, hide_index=True, use_container_width=True)
    st.download_button("결과 CSV 다운로드", data.to_csv(index=False).encode("utf-8-sig"), "team_classification.csv", "text/csv")
    st.subheader("검토 우선 이미지")
    flagged = [row for row in result.rows if row.review_required][:12]
    if not flagged:
        st.success("현재 기준에서 검토 대상이 없습니다.")
    for start in range(0, len(flagged), 4):
        for col, row in zip(st.columns(4), flagged[start:start + 4]):
            with col:
                st.image(cv2.cvtColor(row.image_bgr, cv2.COLOR_BGR2RGB), caption=f"{row.filename} · {row.team} · {row.confidence:.2f}")

st.warning("TEAM_A/B는 실제 팀명이 아니며 신뢰도는 정답 정확도가 아닙니다.")
