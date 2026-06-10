# Crop Monitoring System

基于 Python、OpenCV 和 Flask 的作物生长状态监测演示系统，包含：

- 模拟农田图像生成
- 作物区域分割
- 株高与叶面积估算
- 生长阶段判定
- 可视化结果导出
- JSON / CSV 报告输出
- Web 上传与分析界面

## Project Structure

```text
MonitoringSystem/
├── main.py
├── web_app.py
├── requirements.txt
├── static/
├── templates/
├── data/
│   ├── raw/
│   ├── uploads/
│   ├── reports/
│   └── visualizations/
└── crop_monitor/
    ├── __init__.py
    ├── config.py
    ├── data_generator.py
    ├── image_processing.py
    ├── metrics.py
    ├── monitor.py
    ├── report.py
    └── visualization.py
```

## Install

```bash
pip install -r requirements.txt
```

## Run CLI Demo

```bash
python main.py
```

## Run Flask Web

```bash
python web_app.py
```

然后访问 `http://127.0.0.1:5000`。

## Features

- 点击“生成并分析模拟样本”可自动生成示例数据并输出完整报告
- 上传本地图片可执行单张图像分析
- 页面可直接查看原图、可视化结果和指标数据
- 报告可下载为 CSV 与 JSON

## Notes

- 当前版本使用 ExG + HSV 颜色分割和规则分类逻辑进行演示
- 后续可替换为 YOLOv8 分割模型和 CNN 生长阶段分类器
# MonitoringSystem
# MonitoringSystem
