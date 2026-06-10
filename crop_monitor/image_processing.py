from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from .config import SystemConfig


def load_image(image_path: Path) -> np.ndarray:
    image = cv2.imread(str(image_path))
    if image is None:
        raise FileNotFoundError(f"Unable to read image: {image_path}")
    return image


def segment_crop(image_bgr: np.ndarray, config: SystemConfig) -> np.ndarray:
    """
    Segment green crop regions from a soil-like background.

    The implementation combines ExG with HSV thresholding to keep the demo
    robust against the synthetic background noise.
    """
    image_float = image_bgr.astype(np.float32)
    b_channel, g_channel, r_channel = cv2.split(image_float)

    excess_green = 2 * g_channel - r_channel - b_channel
    exg_mask = np.where(excess_green > 35, 255, 0).astype(np.uint8)

    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    lower_green = np.array([25, 40, 40], dtype=np.uint8)
    upper_green = np.array([95, 255, 255], dtype=np.uint8)
    hsv_mask = cv2.inRange(hsv, lower_green, upper_green)

    combined_mask = cv2.bitwise_and(exg_mask, hsv_mask)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    cleaned = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel)

    return _filter_small_components(cleaned, config.min_component_area)


def _filter_small_components(mask: np.ndarray, min_area: int) -> np.ndarray:
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    filtered = np.zeros_like(mask)
    for label_id in range(1, num_labels):
        area = stats[label_id, cv2.CC_STAT_AREA]
        if area >= min_area:
            filtered[labels == label_id] = 255
    return filtered
