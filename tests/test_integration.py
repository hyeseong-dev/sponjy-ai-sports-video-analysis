import shutil

import pytest

from src.legacy import clip_modules, sample_dir, team, tracking


def test_team_sample_analysis():
    svc = team()
    paths = sorted(sample_dir("02_uniform_team_classification", "data/player_images").glob("*.jpg"))[:6]
    result = svc.analyse_paths(paths)
    assert len(result.rows) == 6
    assert {row.team for row in result.rows} == {"TEAM_A", "TEAM_B"}


def test_tracking_sample_analysis():
    svc = tracking()
    frame = svc.load_tracking_data(sample_dir("03_tracking_report", "data/tracking/tracking_sample.csv"), "csv")
    quality = svc.build_quality_report(frame)
    players = svc.calculate_player_stats(svc.prepare_analysis_data(frame))
    assert quality.rows == 3995
    assert quality.players == 12
    assert len(players) == 12


def test_clip_time_validation_without_external_process():
    video, _, _ = clip_modules()
    assert video.parse_timestamp("01:05") == 65
    assert video.validate_clip_range(2, 12, 20) == 10


@pytest.mark.skipif(shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None, reason="FFmpeg가 필요합니다.")
def test_clip_and_thumbnails_with_sample(tmp_path):
    video, thumbnail, _ = clip_modules()
    source = sorted(sample_dir("04_clip_thumbnail", "data/source_videos").glob("*.mp4"))[0]
    clip = video.generate_clip(source, tmp_path / "clip.mp4", 0, 2)
    candidates = thumbnail.generate_thumbnail_candidates(clip, tmp_path / "thumbnails")
    assert clip.stat().st_size > 0
    assert len(candidates) == 3
    assert all(item.path.is_file() for item in candidates)
