from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SystemConfig:
    project_root: Path
    raw_data_dir: Path
    upload_dir: Path
    report_dir: Path
    visualization_dir: Path
    image_width: int = 640
    image_height: int = 480
    pixels_per_cm: float = 6.0
    min_component_area: int = 300


def build_default_config(project_root: Path) -> SystemConfig:
    data_dir = project_root / "data"
    return SystemConfig(
        project_root=project_root,
        raw_data_dir=data_dir / "raw",
        upload_dir=data_dir / "uploads",
        report_dir=data_dir / "reports",
        visualization_dir=data_dir / "visualizations",
    )
