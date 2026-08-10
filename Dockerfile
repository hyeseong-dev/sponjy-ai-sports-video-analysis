FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    YOLO_CONFIG_DIR=/app/.cache/ultralytics

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY projects/00_all_in_one/requirements.txt /app/projects/00_all_in_one/requirements.txt
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r /app/projects/00_all_in_one/requirements.txt

COPY projects/00_all_in_one /app/projects/00_all_in_one
COPY projects/01_pose_detection/src /app/projects/01_pose_detection/src
COPY projects/01_pose_detection/data /app/projects/01_pose_detection/data
COPY projects/02_uniform_team_classification/src /app/projects/02_uniform_team_classification/src
COPY projects/02_uniform_team_classification/data /app/projects/02_uniform_team_classification/data
COPY projects/03_tracking_report/src /app/projects/03_tracking_report/src
COPY projects/03_tracking_report/data /app/projects/03_tracking_report/data
COPY projects/04_clip_thumbnail/src /app/projects/04_clip_thumbnail/src
COPY projects/04_clip_thumbnail/data /app/projects/04_clip_thumbnail/data

WORKDIR /app/projects/00_all_in_one
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)" || exit 1
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
