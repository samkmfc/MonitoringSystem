from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import pandas as pd


def export_reports(records: Iterable[dict], output_dir: Path) -> pd.DataFrame:
    output_dir.mkdir(parents=True, exist_ok=True)
    dataframe = pd.DataFrame(list(records))

    csv_path = output_dir / "monitoring_report.csv"
    json_path = output_dir / "monitoring_report.json"

    dataframe.to_csv(csv_path, index=False, encoding="utf-8-sig")
    json_path.write_text(
        json.dumps(dataframe.to_dict(orient="records"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return dataframe
