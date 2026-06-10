from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np

from .config import SystemConfig


@dataclass(frozen=True)
class SyntheticPlantSpec:
    stem_height_px: int
    stem_width_px: int
    leaf_count: int
    leaf_size_px: tuple[int, int]


class SyntheticCropGenerator:
    """Generate simple field-like images for demonstration and testing."""

    def __init__(self, config: SystemConfig) -> None:
        self.config = config

    def generate_dataset(self, output_dir: Path, plant_specs: Iterable[SyntheticPlantSpec]) -> list[Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        generated_paths: list[Path] = []

        for index, spec in enumerate(plant_specs, start=1):
            image = self._generate_single_image(spec, seed=index)
            output_path = output_dir / f"synthetic_crop_{index:02d}.png"
            cv2.imwrite(str(output_path), image)
            generated_paths.append(output_path)

        return generated_paths

    def _generate_single_image(self, spec: SyntheticPlantSpec, seed: int) -> np.ndarray:
        rng = np.random.default_rng(seed)
        canvas = np.full(
            (self.config.image_height, self.config.image_width, 3),
            fill_value=(70, 95, 135),
            dtype=np.uint8,
        )

        self._add_soil_texture(canvas, rng)
        self._draw_plant(canvas, spec, rng)
        return canvas

    def _add_soil_texture(self, image: np.ndarray, rng: np.random.Generator) -> None:
        noise = rng.integers(-18, 18, size=image.shape, dtype=np.int16)
        textured = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        image[:] = textured

    def _draw_plant(self, image: np.ndarray, spec: SyntheticPlantSpec, rng: np.random.Generator) -> None:
        base_x = self.config.image_width // 2 + int(rng.integers(-40, 40))
        base_y = self.config.image_height - 40
        top_y = max(40, base_y - spec.stem_height_px)

        stem_color = (45, 155, 45)
        leaf_color = (35, 185, 55)

        cv2.rectangle(
            image,
            (base_x - spec.stem_width_px // 2, top_y),
            (base_x + spec.stem_width_px // 2, base_y),
            stem_color,
            thickness=-1,
        )

        vertical_positions = np.linspace(base_y - 20, top_y + 20, num=max(spec.leaf_count, 1), dtype=int)
        for idx, center_y in enumerate(vertical_positions):
            direction = -1 if idx % 2 == 0 else 1
            offset_x = int(direction * rng.integers(25, 70))
            center_x = base_x + offset_x
            axis_major, axis_minor = spec.leaf_size_px
            angle = int(25 * direction + rng.integers(-12, 12))
            cv2.ellipse(
                image,
                (center_x, int(center_y)),
                (axis_major, axis_minor),
                angle,
                0,
                360,
                leaf_color,
                thickness=-1,
            )

        for _ in range(8):
            weed_center = (
                int(rng.integers(25, self.config.image_width - 25)),
                int(rng.integers(self.config.image_height - 120, self.config.image_height - 20)),
            )
            weed_axes = (int(rng.integers(8, 16)), int(rng.integers(4, 10)))
            cv2.ellipse(image, weed_center, weed_axes, int(rng.integers(0, 180)), 0, 360, (25, 135, 40), -1)


def build_default_plant_specs() -> list[SyntheticPlantSpec]:
    return [
        SyntheticPlantSpec(stem_height_px=40, stem_width_px=12, leaf_count=3, leaf_size_px=(28, 10)),
        SyntheticPlantSpec(stem_height_px=180, stem_width_px=16, leaf_count=6, leaf_size_px=(42, 14)),
        SyntheticPlantSpec(stem_height_px=340, stem_width_px=22, leaf_count=9, leaf_size_px=(60, 20)),
    ]
