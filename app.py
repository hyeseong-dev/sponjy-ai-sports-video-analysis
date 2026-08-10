import streamlit as st
from dotenv import load_dotenv

from src.ui import apply_theme, sidebar_status

load_dotenv()
st.set_page_config(page_title="SPONJY AI Video Analysis", page_icon="⚽", layout="wide")
apply_theme()
sidebar_status()

pages = {
    "ALL-IN-ONE": [st.Page("pages/home.py", title="홈", icon="🏠", default=True)],
    "분석": [
        st.Page("pages/pose_quality.py", title="포즈 품질 평가", icon="🏃"),
        st.Page("pages/team_classification.py", title="유니폼 팀 분류", icon="👕"),
        st.Page("pages/tracking_report.py", title="트래킹 리포트", icon="📊"),
    ],
    "콘텐츠": [st.Page("pages/clip_thumbnail.py", title="숏클립·썸네일", icon="🎬")],
}
st.navigation(pages).run()
