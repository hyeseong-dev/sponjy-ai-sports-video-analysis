import os
import shutil

import streamlit as st

from src.ui import OUTPUT_DIR, page_header

page_header("SPONJY AI VIDEO ANALYSIS", "스포츠 영상 분석 ALL-IN-ONE", "포즈 품질, 유니폼 팀 분류, 트래킹 리포트와 숏클립 제작을 한 앱에서 실행합니다.")

cards = [
    ("🏃", "포즈 품질 평가", "전체 화면과 3분할 포즈 추론의 검출·신뢰도·처리시간을 비교합니다."),
    ("👕", "유니폼 팀 분류", "선수 이미지의 대표색을 이용해 두 팀으로 군집화하고 검토 대상을 찾습니다."),
    ("📊", "트래킹 리포트", "선수·공 좌표를 검증하고 통계, 이동 경로와 히트맵을 생성합니다."),
    ("🎬", "숏클립·썸네일", "선택한 1~15초 구간을 클립과 대표 프레임 세 장으로 만듭니다."),
]
for columns, pair in zip([st.columns(2), st.columns(2)], [cards[:2], cards[2:]]):
    for column, (icon, title, body) in zip(columns, pair):
        with column:
            st.subheader(f"{icon} {title}")
            st.write(body)

st.divider()
st.subheader("실행 환경")
c1, c2, c3 = st.columns(3)
c1.metric("OpenAI API", "준비됨" if os.getenv("OPENAI_API_KEY") else "선택 기능 비활성")
c2.metric("FFmpeg", "준비됨" if shutil.which("ffmpeg") and shutil.which("ffprobe") else "설치 필요")
c3.metric("결과 폴더", str(len([p for p in OUTPUT_DIR.iterdir() if p.is_dir()])))
st.info("정답 라벨이 제공되지 않은 프로젝트의 검출 수와 신뢰도는 정확도가 아닌 대리지표입니다.")
