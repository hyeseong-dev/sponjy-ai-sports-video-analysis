# SPONJY AI Video Analysis — ALL-IN-ONE

Project 01~04의 스포츠 영상 분석 기능을 하나의 Streamlit 앱에서 실행하는 로컬 MVP입니다.

- Project 01: 선수 포즈 검출 품질 평가
- Project 02: 유니폼 기반 팀 자동 분류
- Project 03: 트래킹 데이터 경기 리포트
- Project 04: 자동 숏클립·썸네일 생성

네 기능은 메뉴별로 독립 실행됩니다. 원본 영상과 이미지는 로컬에서 처리하며, OpenAI 기능을 사용하지 않아도 핵심 분석 기능은 동작합니다.

## 주요 기능

### 포즈 품질 평가

- 제공 샘플 또는 MP4 업로드
- 공개 YOLO 포즈 모델 실행
- 전체 화면과 좌·중앙·우 3분할 추론 비교
- 검출 수, 관절점 신뢰도와 처리시간 표시
- 비교 영상, 관절점 CSV와 요약 CSV 다운로드

### 유니폼 팀 분류

- 제공 선수 이미지 또는 JPG·PNG 다중 업로드
- 상체 ROI와 Lab 대표색 추출
- 결정론적 2군집 `TEAM_A`·`TEAM_B` 분류
- 신뢰도와 검토 필요 이미지 표시
- 결과 CSV 다운로드

### 트래킹 리포트

- 제공 샘플 또는 CSV·JSON 업로드
- 결측값, 가림, 중복과 코트 범위 검사
- 선수·팀별 이동거리와 평균·최고 속도 계산
- 이동 경로, 공 좌표와 활동 밀도 히트맵
- 선수 통계 CSV 다운로드
- 검증된 집계 통계 기반 OpenAI 경기 요약

### 숏클립·썸네일

- 제공 샘플 또는 MP4 업로드
- 초, `MM:SS`, `HH:MM:SS` 시간 입력
- 1~15초 H.264/AAC MP4 생성
- 10%, 50%, 90% 지점 썸네일과 선명도 표시
- MP4와 JPG 다운로드
- 사용자 장면 설명 기반 OpenAI 제목·설명 생성

## 프로젝트 구조

```text
00_all_in_one/
├── app.py                    # Streamlit 진입점과 메뉴 구성
├── pages/                    # 기능별 화면
├── src/
│   ├── legacy.py             # 기존 01~04 서비스 모듈 연결
│   └── ui.py                 # 공통 UI·파일 처리
├── assets/theme.css          # 공통 스타일
├── models/                   # 포즈 모델 캐시
├── output/                   # 실행 결과
├── tests/                    # 단위·통합·smoke 테스트
├── .env.example
├── Dockerfile
├── compose.yaml
├── requirements.txt
└── PLAN.md
```

통합 앱은 검증된 기존 프로젝트의 `src` 서비스 코드를 불러와 사용합니다. 따라서 저장소의 `projects/01_pose_detection`부터 `projects/04_clip_thumbnail`까지의 디렉터리가 함께 있어야 합니다.

## 빠른 실행 — Docker 권장

### 요구사항

- Docker Desktop
- Linux 컨테이너 실행 가능 상태
- 사용 가능한 호스트 포트 `8505`

### 실행

저장소 루트에서 다음과 같이 실행합니다.

```powershell
cd projects\00_all_in_one
Copy-Item .env.example .env
docker compose up --build
```

브라우저에서 <http://localhost:8505>를 엽니다.

백그라운드 실행:

```powershell
docker compose up -d --build
docker compose ps
```

로그 확인:

```powershell
docker compose logs -f sponjy-all-in-one
```

종료:

```powershell
docker compose down
```

`output/`은 호스트와 공유되며, 포즈 모델은 Docker 볼륨에 캐시됩니다.

## Python 로컬 실행

### 요구사항

- Python 3.12
- FFmpeg와 ffprobe
- 포즈 모델을 처음 내려받을 때 사용할 인터넷 연결

### 설치 및 실행

```powershell
cd projects\00_all_in_one
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

Streamlit 기본 주소는 <http://localhost:8501>입니다. 다른 앱이 포트를 사용 중이면 다음과 같이 실행합니다.

```powershell
streamlit run app.py --server.port 8505
```

## OpenAI 설정

AI 기능은 선택 사항입니다. `.env`에 다음 값을 입력합니다.

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-5-mini
HOST_PORT=8505
```

- API Key가 없으면 AI 버튼만 사용할 수 없습니다.
- 트래킹 리포트에는 계산된 집계 통계만 전송합니다.
- 클립 문구 생성에는 사용자가 입력한 장면 설명만 전송합니다.
- 원본 영상, 이미지와 트래킹 원본 파일은 OpenAI로 전송하지 않습니다.
- 실제 API Key를 소스코드, `.env.example` 또는 Git에 저장하지 마세요.

환경변수 변경 후에는 앱 또는 Docker 컨테이너를 다시 시작해야 합니다.

## 사용 방법

1. 왼쪽 메뉴에서 실행할 기능을 선택합니다.
2. 제공 샘플 또는 사용자 파일을 선택합니다.
3. 필요한 분석 옵션을 설정합니다.
4. 실행 버튼을 누릅니다.
5. 결과 화면을 검토하고 CSV, MP4 또는 JPG를 다운로드합니다.

포즈 분석은 CPU에서 시간이 오래 걸릴 수 있습니다. 처음에는 `yolo11n-pose.pt`, 큰 프레임 간격과 작은 최대 분석 프레임 수로 시험하는 것을 권장합니다.

## 테스트

### 로컬 테스트

```powershell
cd projects\00_all_in_one
python -m pytest -q
```

로컬에 FFmpeg가 없으면 클립 생성 통합 테스트 한 건은 자동으로 생략됩니다.

### Docker 테스트

```powershell
cd projects\00_all_in_one
docker compose build
docker compose run --rm sponjy-all-in-one python -m pytest -q
```

테스트 범위:

- 기존 네 프로젝트 서비스 모듈 로딩
- 샘플 데이터 경로 확인
- 유니폼 샘플 분류
- 트래킹 샘플 통계 계산
- 시간과 클립 범위 검증
- FFmpeg 클립과 썸네일 3장 생성
- Streamlit Python 파일 컴파일

실제 공개 포즈 모델의 전체 영상 추론은 기본 자동 테스트에서 제외하고 브라우저 smoke test로 확인합니다.

## 출력과 캐시

```text
output/
├── pose_<작업 ID>/
│   ├── pose_comparison.mp4
│   ├── pose_detections.csv
│   ├── pose_comparison_summary.csv
│   └── failures/
└── clip_<작업 ID>/
    ├── clip.mp4
    └── thumbnails/
```

- 결과 파일은 Git에 포함하지 않습니다.
- 필요하지 않은 결과는 사용자가 직접 삭제할 수 있습니다.
- 포즈 모델 파일은 `models/` 또는 Docker의 `pose-model-cache` 볼륨에 저장됩니다.

## 문제 해결

### Docker 포트 충돌

`.env`에서 호스트 포트를 변경합니다.

```dotenv
HOST_PORT=8510
```

이후 `http://localhost:8510`으로 접속합니다.

### FFmpeg 설치 필요 표시

로컬 실행에서는 다음 명령으로 설치 여부를 확인합니다.

```powershell
ffmpeg -version
ffprobe -version
```

Docker 이미지에는 FFmpeg가 포함되어 있으므로 설치가 어렵다면 Docker 실행을 사용하세요.

### 포즈 모델 다운로드 실패

- 인터넷 연결을 확인합니다.
- `models/` 디렉터리의 쓰기 권한을 확인합니다.
- Docker에서는 모델 캐시 볼륨이 생성됐는지 확인합니다.

### OpenAI 기능만 실패

- `.env`의 `OPENAI_API_KEY`를 확인합니다.
- 앱 또는 컨테이너를 재시작합니다.
- 핵심 영상·데이터 결과가 정상이라면 AI 오류는 해당 결과를 삭제하지 않습니다.

### Docker 상태 확인

```powershell
docker compose ps
docker compose logs --tail 100 sponjy-all-in-one
```

상태가 `healthy`이면 Streamlit 서버가 정상 동작 중입니다.

## 해석 시 주의사항

- 포즈 검출 수와 모델 신뢰도는 정답 정확도가 아닙니다.
- 유니폼 분류의 `TEAM_A/B`는 실제 팀명이 아닌 군집 식별자입니다.
- 트래킹 통계는 입력 좌표의 결측·가림·범위 오류에 영향을 받습니다.
- 썸네일 선명도는 장면의 중요도가 아닌 픽셀 경계 변화량입니다.
- AI 문장은 계산 결과를 읽기 쉽게 정리하는 보조 기능이며 사용자가 검토해야 합니다.

## MVP 제외 범위

- 네 기능을 자동으로 연결하는 분석 파이프라인
- 회원가입, 권한, 결제와 데이터베이스
- 클라우드 저장과 공개 서비스 운영
- 자동 이벤트 탐지와 추천 클립
- 포즈 결과 기반 선수 추적
- 팀 분류 결과와 트래킹 데이터 자동 연결
- 모델 학습과 파인튜닝
- 다중 사용자 작업 큐와 GPU 전용 배포

