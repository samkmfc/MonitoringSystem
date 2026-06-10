from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

from crop_monitor.config import build_default_config
from crop_monitor.data_generator import SyntheticCropGenerator, build_default_plant_specs
from crop_monitor.monitor import CropMonitorSystem
from crop_monitor.report import export_reports
from main import ensure_directories


ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}


def create_app() -> Flask:
    project_root = Path(__file__).resolve().parent
    ensure_directories(project_root)
    config = build_default_config(project_root)
    monitor_system = CropMonitorSystem(config)
    generator = SyntheticCropGenerator(config)

    app = Flask(__name__)
    app.config["SECRET_KEY"] = "crop-monitor-demo-secret"

    @app.route("/", methods=["GET"])
    def index():
        records = _build_display_records(_load_report_records(config.report_dir))
        return render_template(
            "index.html",
            records=records,
            report_exists=(config.report_dir / "monitoring_report.csv").exists(),
        )

    @app.route("/generate-demo", methods=["POST"])
    def generate_demo():
        generator.generate_dataset(config.raw_data_dir, build_default_plant_specs())
        records = monitor_system.process_directory(config.raw_data_dir)
        report_df = export_reports(records, config.report_dir)
        flash(f"已生成 {len(report_df)} 张模拟图像并完成批量分析。", "success")
        return redirect(url_for("index"))

    @app.route("/analyze-upload", methods=["POST"])
    def analyze_upload():
        upload = request.files.get("image")
        if upload is None or upload.filename is None or not upload.filename.strip():
            flash("请选择一张图片后再提交。", "error")
            return redirect(url_for("index"))

        suffix = Path(upload.filename).suffix.lower()
        if suffix not in ALLOWED_EXTENSIONS:
            flash("仅支持 PNG、JPG、JPEG、BMP 格式。", "error")
            return redirect(url_for("index"))

        safe_stem = Path(secure_filename(upload.filename)).stem or "upload"
        unique_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:8]}_{safe_stem}{suffix}"
        upload_path = config.upload_dir / unique_name
        upload.save(upload_path)

        try:
            record = monitor_system.process_image(upload_path)
        except Exception as exc:
            flash(f"图片处理失败：{exc}", "error")
            return redirect(url_for("index"))

        existing_records = _load_report_records(config.report_dir)
        updated_records = [record, *existing_records]
        export_reports(updated_records, config.report_dir)
        flash(f"图片 `{upload.filename}` 分析完成。", "success")
        return redirect(url_for("index"))

    @app.route("/files/<category>/<path:filename>", methods=["GET"])
    def serve_file(category: str, filename: str):
        directory_map = {
            "raw": config.raw_data_dir,
            "uploads": config.upload_dir,
            "visualizations": config.visualization_dir,
            "reports": config.report_dir,
        }
        target_dir = directory_map.get(category)
        if target_dir is None:
            return redirect(url_for("index"))
        return send_from_directory(target_dir, filename)

    return app


def _load_report_records(report_dir: Path) -> list[dict]:
    json_path = report_dir / "monitoring_report.json"
    if not json_path.exists():
        return []

    import json

    return json.loads(json_path.read_text(encoding="utf-8"))


def _build_display_records(records: list[dict]) -> list[dict]:
    normalized_records: list[dict] = []
    for record in records:
        visualization_name = Path(record["visualization"]).name if record.get("visualization") else None
        image_category = record.get("source_category", "raw")
        normalized_records.append(
            {
                **record,
                "image_url": url_for("serve_file", category=image_category, filename=record["filename"]),
                "visualization_url": (
                    url_for("serve_file", category="visualizations", filename=visualization_name)
                    if visualization_name
                    else None
                ),
            }
        )
    return normalized_records


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
