from pathlib import Path

from src.legacy import clip_modules, pose, sample_dir, team, tracking


def test_all_services_load():
    assert callable(pose().split_regions)
    assert callable(team().classify_features)
    assert callable(tracking().load_tracking_data)
    video, thumbnail, gpt = clip_modules()
    assert callable(video.parse_timestamp)
    assert callable(thumbnail.generate_thumbnail_candidates)
    assert callable(gpt.generate_clip_copy)


def test_sample_directories_exist():
    assert sample_dir("01_pose_detection", "data/videos").is_dir()
    assert sample_dir("02_uniform_team_classification", "data/player_images").is_dir()
    assert sample_dir("03_tracking_report", "data/tracking").is_dir()
    assert sample_dir("04_clip_thumbnail", "data/source_videos").is_dir()
