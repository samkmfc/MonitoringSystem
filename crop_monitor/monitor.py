from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .config import SystemConfig
from .image_processing import load_image, segment_crop
from .metrics import extract_crop_metrics
from .visualization import save_visualization


class CropMonitorSystem:
    """Main system entry for per-image processing and batch monitoring."""

    def __init__(self, config: SystemConfig) -> None:
        self.config = config

    def process_image(self, image_path: Path) -> dict:
        image = load_image(image_path)
        mask = segment_crop(image, self.config)
        metrics = extract_crop_metrics(mask, self.config)

        visualization_path = self.config.visualization_dir / f"{image_path.stem}_viz.png"
        save_visualization(image, mask, metrics, visualization_path)

        return {
            "filename": image_path.name,
            "height_cm": metrics.height_cm,
            "leaf_area_cm2": metrics.leaf_area_cm2,
            "stage": metrics.stage,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "source_category": self._resolve_source_category(image_path),
            "visualization": str(visualization_path),
        }

    def process_directory(self, image_dir: Path) -> list[dict]:
        supported_suffixes = {".png", ".jpg", ".jpeg", ".bmp"}
        image_paths = sorted(path for path in image_dir.iterdir() if path.suffix.lower() in supported_suffixes)
        return [self.process_image(image_path) for image_path in image_paths]

    def _resolve_source_category(self, image_path: Path) -> str:
        parent_name = image_path.parent.name.lower()
        if parent_name == self.config.upload_dir.name.lower():
            return "uploads"
        return "raw"
