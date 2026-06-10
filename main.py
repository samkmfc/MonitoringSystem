from __future__ import annotations

from pathlib import Path

from crop_monitor.config import build_default_config
from crop_monitor.data_generator import SyntheticCropGenerator, build_default_plant_specs
from crop_monitor.monitor import CropMonitorSystem
from crop_monitor.report import export_reports


def ensure_directories(project_root: Path) -> None:
    config = build_default_config(project_root)
    for directory in (config.raw_data_dir, config.upload_dir, config.report_dir, config.visualization_dir):
        directory.mkdir(parents=True, exist_ok=True)


def main() -> None:
    project_root = Path(__file__).resolve().parent
    ensure_directories(project_root)
    config = build_default_config(project_root)

    generator = SyntheticCropGenerator(config)
    generator.generate_dataset(config.raw_data_dir, build_default_plant_specs())

    monitor_system = CropMonitorSystem(config)
    records = monitor_system.process_directory(config.raw_data_dir)
    report_df = export_reports(records, config.report_dir)

    print("Monitoring finished.")
    print(report_df.to_string(index=False))
    print(f"\nCSV report: {config.report_dir / 'monitoring_report.csv'}")
    print(f"JSON report: {config.report_dir / 'monitoring_report.json'}")
    print(f"Visualizations: {config.visualization_dir}")


if __name__ == "__main__":
    main()
