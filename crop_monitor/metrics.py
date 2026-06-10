from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from .config import SystemConfig


@dataclass(frozen=True)
class CropMetrics:
    height_px: int
    height_cm: float
    leaf_area_px: int
    leaf_area_cm2: float
    bounding_box: tuple[int, int, int, int]
    contour: np.ndarray
    stage: str


def extract_crop_metrics(mask: np.ndarray, config: SystemConfig) -> CropMetrics:
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError("No crop contour detected in mask.")

    primary_contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(primary_contour)

    crop_only_mask = np.zeros_like(mask)
    cv2.drawContours(crop_only_mask, [primary_contour], contourIdx=-1, color=255, thickness=-1)

    height_px = h
    leaf_area_px = int(cv2.countNonZero(crop_only_mask))
    height_cm = round(height_px / config.pixels_per_cm, 2)
    leaf_area_cm2 = round(leaf_area_px / (config.pixels_per_cm ** 2), 2)
    stage = classify_growth_stage(height_cm)

    return CropMetrics(
        height_px=height_px,
        height_cm=height_cm,
        leaf_area_px=leaf_area_px,
        leaf_area_cm2=leaf_area_cm2,
        bounding_box=(x, y, w, h),
        contour=primary_contour,
        stage=stage,
    )


def classify_growth_stage(height_cm: float) -> str:
    if height_cm < 10:
        return "苗期 (Seedling)"
    if height_cm < 50:
        return "生长期 (Vegetative)"
    return "成熟期 (Mature)"
