from __future__ import annotations

import importlib.util
import sys
import types
from functools import lru_cache
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
PROJECTS_DIR = APP_DIR.parent


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"모듈을 불러올 수 없습니다: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@lru_cache
def pose():
    return _load("sponjy_pose_service", PROJECTS_DIR / "01_pose_detection/src/pose_service.py")


@lru_cache
def team():
    return _load("sponjy_team_classifier", PROJECTS_DIR / "02_uniform_team_classification/src/team_classifier.py")


@lru_cache
def tracking():
    return _load("sponjy_tracking_service", PROJECTS_DIR / "03_tracking_report/src/tracking_service.py")


@lru_cache
def tracking_charts():
    return _load("sponjy_tracking_charts", PROJECTS_DIR / "03_tracking_report/src/chart_service.py")


@lru_cache
def tracking_gpt():
    return _load("sponjy_tracking_gpt", PROJECTS_DIR / "03_tracking_report/src/gpt_service.py")


@lru_cache
def clip_modules():
    package_name = "sponjy_clip"
    if package_name not in sys.modules:
        package = types.ModuleType(package_name)
        package.__path__ = [str(PROJECTS_DIR / "04_clip_thumbnail/src")]
        sys.modules[package_name] = package
    base = PROJECTS_DIR / "04_clip_thumbnail/src"
    video = _load(f"{package_name}.video_service", base / "video_service.py")
    thumbnail = _load(f"{package_name}.thumbnail_service", base / "thumbnail_service.py")
    gpt = _load(f"{package_name}.gpt_service", base / "gpt_service.py")
    return video, thumbnail, gpt


def sample_dir(project: str, relative: str) -> Path:
    return PROJECTS_DIR / project / relative
