from __future__ import annotations

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

from .metrics import CropMetrics


def save_visualization(image_bgr: np.ndarray, mask: np.ndarray, metrics: CropMetrics, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    annotated = image_bgr.copy()
    x, y, w, h = metrics.bounding_box
    cv2.drawContours(annotated, [metrics.contour], contourIdx=-1, color=(0, 0, 255), thickness=2)
    cv2.rectangle(annotated, (x, y), (x + w, y + h), color=(255, 0, 0), thickness=2)
    cv2.putText(
        annotated,
        f"H: {metrics.height_cm} cm",
        (x, max(25, y - 25)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        annotated,
        f"A: {metrics.leaf_area_cm2} cm2",
        (x, max(50, y - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )

    annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
    mask_rgb = cv2.cvtColor(mask, cv2.COLOR_GRAY2RGB)

    english_stage = _extract_english_stage(metrics.stage)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].imshow(annotated_rgb)
    axes[0].set_title("Annotated Crop Image")
    axes[0].axis("off")

    axes[1].imshow(mask_rgb)
    axes[1].set_title(f"Mask | Stage: {english_stage}")
    axes[1].axis("off")

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def _extract_english_stage(stage_label: str) -> str:
    if "(" in stage_label and ")" in stage_label:
        return stage_label.split("(", maxsplit=1)[1].rstrip(")")
    return stage_label
