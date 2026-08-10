import streamlit as st

from src.legacy import sample_dir, tracking, tracking_charts, tracking_gpt
from src.ui import page_header

svc = tracking(); charts = tracking_charts(); ai = tracking_gpt()
page_header("PROJECT 03", "트래킹 데이터 경기 리포트", "선수·공 좌표의 품질을 검사하고 통계, 이동 경로와 활동 밀도를 확인합니다.")

mode = st.radio("입력", ["CSV 샘플", "JSON 샘플", "파일 업로드"], horizontal=True)
upload = st.file_uploader("CSV 또는 JSON", type=["csv", "json"], disabled=mode != "파일 업로드")
include_occluded = st.checkbox("가림 관측 포함", value=True)
include_out = st.checkbox("코트 범위 밖 좌표 포함", value=False)

if st.button("트래킹 데이터 분석", type="primary"):
    try:
        if mode == "CSV 샘플":
            source = sample_dir("03_tracking_report", "data/tracking/tracking_sample.csv"); kind = "csv"
        elif mode == "JSON 샘플":
            source = sample_dir("03_tracking_report", "data/tracking/tracking_sample.json"); kind = "json"
        else:
            if upload is None: raise svc.TrackingDataError("파일을 업로드해 주세요.")
            source = upload.getvalue(); kind = upload.name.rsplit(".", 1)[-1]
        frame = svc.load_tracking_data(source, kind)
        quality = svc.build_quality_report(frame)
        analysis = svc.prepare_analysis_data(frame, include_occluded=include_occluded, include_out_of_bounds=include_out)
        players = svc.calculate_player_stats(analysis)
        teams = svc.calculate_team_stats(players)
        st.session_state.tracking_result = (analysis, quality, players, teams)
    except Exception as exc:
        st.error(str(exc))

result = st.session_state.get("tracking_result")
if result:
    frame, quality, players, teams = result
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("행", f"{quality.rows:,}"); c2.metric("선수", quality.players); c3.metric("팀", quality.teams); c4.metric("가림", quality.occluded_rows)
    qa, stats, paths, heat, report = st.tabs(["데이터 QA", "통계", "이동 경로", "히트맵", "AI 요약"])
    with qa: st.json(quality.to_dict())
    with stats:
        st.subheader("팀 통계"); st.dataframe(teams, hide_index=True, use_container_width=True)
        st.subheader("선수 통계"); st.dataframe(players, hide_index=True, use_container_width=True)
        st.download_button("선수 통계 CSV", players.to_csv(index=False).encode("utf-8-sig"), "player_stats.csv", "text/csv")
    with paths:
        selected = st.multiselect("선수", players.player_id.tolist(), default=players.player_id.tolist()[:3])
        plot_data = frame[frame.player_id.isin(selected)]
        if not plot_data.empty: st.plotly_chart(charts.movement_figure(plot_data), use_container_width=True)
    with heat: st.plotly_chart(charts.heatmap_figure(frame), use_container_width=True)
    with report:
        focus = st.text_input("분석 초점", "전체 경기")
        if st.button("AI 경기 요약 생성"):
            try: st.session_state.tracking_report_text = ai.generate_match_report(svc.summary_payload(players, teams, quality), focus)
            except Exception as exc: st.error(str(exc))
        if st.session_state.get("tracking_report_text"): st.markdown(st.session_state.tracking_report_text)

st.caption("AI에는 원본 데이터가 아니라 화면에서 계산된 집계 통계만 전달합니다.")
