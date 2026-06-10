from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


PROJECT_ROOT = Path(__file__).resolve().parent
REPORT_PATH = PROJECT_ROOT / "data" / "reports" / "monitoring_report.json"
OUTPUT_DIR = PROJECT_ROOT / "deliverables"
OUTPUT_PPT = OUTPUT_DIR / "作物生长监测系统汇报.pptx"
CHART_PATH = OUTPUT_DIR / "metrics_summary.png"


def load_records() -> list[dict]:
    if not REPORT_PATH.exists():
        raise FileNotFoundError(f"Missing report file: {REPORT_PATH}")
    records = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    for record in records:
        record["stage_cn"] = normalize_stage(record["stage"], float(record["height_cm"]))
    return records


def normalize_stage(raw_stage: str, height_cm: float) -> str:
    if height_cm < 10:
        return "苗期"
    if height_cm < 50:
        return "生长期"
    return "成熟期"


def build_summary_chart(records: list[dict]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    names = [record["filename"].replace(".png", "") for record in records]
    heights = [float(record["height_cm"]) for record in records]
    areas = [float(record["leaf_area_cm2"]) for record in records]

    plt.style.use("default")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), facecolor="#F4EBDD")
    bar_colors = ["#577A4D", "#7E9E52", "#D17842"]

    axes[0].bar(names, heights, color=bar_colors)
    axes[0].set_title("Plant Height (cm)")
    axes[0].set_ylabel("cm")
    axes[0].grid(axis="y", linestyle="--", alpha=0.3)

    axes[1].bar(names, areas, color=bar_colors)
    axes[1].set_title("Leaf Area (cm2)")
    axes[1].set_ylabel("cm2")
    axes[1].grid(axis="y", linestyle="--", alpha=0.3)

    for axis in axes:
        axis.set_facecolor("#FFF9F0")
        for tick in axis.get_xticklabels():
            tick.set_rotation(10)

    fig.tight_layout()
    fig.savefig(CHART_PATH, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def add_textbox(slide, left, top, width, height, text, font_size=20, bold=False, color=(29, 42, 28)):
    textbox = slide.shapes.add_textbox(left, top, width, height)
    frame = textbox.text_frame
    frame.clear()
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.size = Pt(font_size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = RGBColor(*color)
    return textbox


def add_bullet_list(slide, left, top, width, height, items, font_size=18, color=(65, 73, 60)):
    textbox = slide.shapes.add_textbox(left, top, width, height)
    frame = textbox.text_frame
    frame.word_wrap = True
    frame.clear()
    first = True
    for item in items:
        paragraph = frame.paragraphs[0] if first else frame.add_paragraph()
        paragraph.text = item
        paragraph.level = 0
        paragraph.font.size = Pt(font_size)
        paragraph.font.color.rgb = RGBColor(*color)
        first = False
    return textbox


def add_title(slide, title: str, subtitle: str | None = None) -> None:
    add_textbox(slide, Inches(0.7), Inches(0.45), Inches(8.8), Inches(0.6), title, font_size=28, bold=True)
    if subtitle:
        add_textbox(slide, Inches(0.72), Inches(1.05), Inches(8.5), Inches(0.4), subtitle, font_size=12, color=(114, 97, 74))


def add_background(slide, color=(244, 235, 221)) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(*color)


def add_panel(slide, left, top, width, height, fill=(255, 249, 240), line=(219, 203, 177)):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(*fill)
    shape.line.color.rgb = RGBColor(*line)
    return shape


def create_presentation(records: list[dict]) -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    add_cover_slide(prs)
    add_overview_slide(prs)
    add_architecture_slide(prs)
    add_algorithm_slide(prs)
    add_results_slide(prs, records)
    add_visual_slide(prs, records)
    add_value_slide(prs)
    add_next_steps_slide(prs)
    return prs


def add_cover_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, (240, 232, 214))
    banner = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    banner.fill.solid()
    banner.fill.fore_color.rgb = RGBColor(240, 232, 214)
    banner.line.fill.background()

    accent = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(8.8), Inches(0), Inches(4.6), Inches(7.5))
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor(74, 108, 66)
    accent.line.fill.background()

    add_textbox(slide, Inches(0.85), Inches(1.0), Inches(7.0), Inches(0.6), "自动化农田作物生长状态监测系统", font_size=28, bold=True)
    add_textbox(slide, Inches(0.86), Inches(1.8), Inches(5.8), Inches(1.4), "项目汇报 PPT", font_size=24, bold=True, color=(209, 120, 66))
    add_textbox(
        slide,
        Inches(0.88),
        Inches(2.65),
        Inches(6.8),
        Inches(1.5),
        "基于 Python、OpenCV 与 Flask 的智慧农业演示平台\n实现模拟数据生成、图像分割、生长指标提取、阶段分类和 Web 展示。",
        font_size=18,
        color=(70, 76, 64),
    )
    add_textbox(slide, Inches(0.88), Inches(6.45), Inches(4.0), Inches(0.4), "汇报日期：2026-06-01", font_size=12, color=(114, 97, 74))


def add_overview_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "1. 项目背景与目标", "Problem / Goal")
    add_panel(slide, Inches(0.7), Inches(1.5), Inches(5.8), Inches(4.9))
    add_panel(slide, Inches(6.8), Inches(1.5), Inches(5.8), Inches(4.9), fill=(228, 239, 214))
    add_textbox(slide, Inches(1.0), Inches(1.8), Inches(4.5), Inches(0.4), "业务痛点", font_size=22, bold=True)
    add_bullet_list(
        slide,
        Inches(1.0),
        Inches(2.35),
        Inches(4.9),
        Inches(3.6),
        [
            "传统农田巡检依赖人工，效率低且主观性强",
            "作物株高、叶面积、生长阶段缺乏统一量化方式",
            "缺少轻量级、可快速演示的智慧农业监测原型",
        ],
    )
    add_textbox(slide, Inches(7.1), Inches(1.8), Inches(4.5), Inches(0.4), "项目目标", font_size=22, bold=True)
    add_bullet_list(
        slide,
        Inches(7.1),
        Inches(2.35),
        Inches(4.9),
        Inches(3.6),
        [
            "构建一套端到端作物生长监测演示系统",
            "支持图像分割、指标测量、阶段分类与报告生成",
            "提供 Web 界面，支撑汇报展示与后续扩展",
        ],
    )


def add_architecture_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "2. 系统架构", "Architecture")

    steps = [
        ("输入层", "模拟图像 / 上传图片", (214, 228, 198)),
        ("预处理层", "读取图像 + ExG/HSV 分割", (237, 228, 205)),
        ("分析层", "株高估算 + 叶面积计算 + 阶段判定", (214, 228, 198)),
        ("输出层", "可视化图像 + CSV/JSON 报告 + Flask 页面", (237, 228, 205)),
    ]

    left = Inches(0.9)
    top = Inches(2.3)
    width = Inches(2.6)
    height = Inches(1.65)
    gap = Inches(0.35)

    for index, (title, body, fill) in enumerate(steps):
        box_left = left + index * (width + gap)
        add_panel(slide, box_left, top, width, height, fill=fill)
        add_textbox(slide, box_left + Inches(0.18), top + Inches(0.22), Inches(2.1), Inches(0.3), title, font_size=20, bold=True)
        add_textbox(slide, box_left + Inches(0.18), top + Inches(0.7), Inches(2.15), Inches(0.7), body, font_size=15, color=(74, 78, 64))
        if index < len(steps) - 1:
            arrow = slide.shapes.add_shape(
                MSO_AUTO_SHAPE_TYPE.CHEVRON,
                box_left + width + Inches(0.05),
                top + Inches(0.55),
                Inches(0.22),
                Inches(0.45),
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = RGBColor(209, 120, 66)
            arrow.line.fill.background()

    add_bullet_list(
        slide,
        Inches(1.0),
        Inches(5.0),
        Inches(11.3),
        Inches(1.4),
        [
            "模块化代码结构：数据生成、图像处理、指标提取、可视化、报告导出、Web 接口相互解耦",
            "支持后续接入 YOLOv8 分割模型、CNN 分类器或数据库持久化能力",
        ],
        font_size=16,
    )


def add_algorithm_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "3. 核心算法说明", "Algorithm")

    add_panel(slide, Inches(0.7), Inches(1.5), Inches(3.8), Inches(4.9))
    add_panel(slide, Inches(4.75), Inches(1.5), Inches(3.8), Inches(4.9))
    add_panel(slide, Inches(8.8), Inches(1.5), Inches(3.8), Inches(4.9))

    add_textbox(slide, Inches(1.0), Inches(1.8), Inches(2.5), Inches(0.4), "图像分割", font_size=22, bold=True)
    add_bullet_list(
        slide,
        Inches(1.0),
        Inches(2.35),
        Inches(3.0),
        Inches(3.3),
        [
            "读取 BGR 图像",
            "计算 ExG = 2G - R - B",
            "结合 HSV 绿色阈值生成 Mask",
            "形态学开闭运算消除噪声",
        ],
        font_size=16,
    )

    add_textbox(slide, Inches(5.05), Inches(1.8), Inches(2.5), Inches(0.4), "指标提取", font_size=22, bold=True)
    add_bullet_list(
        slide,
        Inches(5.05),
        Inches(2.35),
        Inches(3.0),
        Inches(3.3),
        [
            "基于最大轮廓定位目标",
            "通过外接矩形高度估算株高",
            "统计前景像素面积估算叶面积",
            "按像素比例尺转换为厘米 / 平方厘米",
        ],
        font_size=16,
    )

    add_textbox(slide, Inches(9.1), Inches(1.8), Inches(2.7), Inches(0.4), "阶段分类", font_size=22, bold=True)
    add_bullet_list(
        slide,
        Inches(9.1),
        Inches(2.35),
        Inches(3.0),
        Inches(3.3),
        [
            "株高 < 10 cm：苗期",
            "10 cm <= 株高 < 50 cm：生长期",
            "株高 >= 50 cm：成熟期",
            "已预留模型化分类替换接口",
        ],
        font_size=16,
    )


def add_results_slide(prs: Presentation, records: list[dict]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "4. 运行结果与指标", "Results")

    add_panel(slide, Inches(0.7), Inches(1.45), Inches(7.0), Inches(5.4))
    add_panel(slide, Inches(7.95), Inches(1.45), Inches(4.7), Inches(5.4), fill=(228, 239, 214))

    headers = ["样本", "株高(cm)", "叶面积(cm2)", "阶段"]
    values = [[r["filename"], f'{r["height_cm"]}', f'{r["leaf_area_cm2"]}', r["stage_cn"]] for r in records]
    col_x = [0.95, 3.4, 4.9, 6.35]

    for idx, header in enumerate(headers):
        add_textbox(slide, Inches(col_x[idx]), Inches(1.8), Inches(1.25), Inches(0.3), header, font_size=16, bold=True)

    start_y = 2.35
    row_gap = 0.9
    for row_idx, row in enumerate(values):
        row_top = Inches(start_y + row_idx * row_gap)
        row_shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.9), row_top, Inches(6.45), Inches(0.62))
        row_shape.fill.solid()
        row_shape.fill.fore_color.rgb = RGBColor(251, 247, 239)
        row_shape.line.color.rgb = RGBColor(231, 220, 197)
        for col_idx, text in enumerate(row):
            add_textbox(slide, Inches(col_x[col_idx]), row_top + Inches(0.13), Inches(1.3), Inches(0.2), text, font_size=15)

    add_textbox(slide, Inches(8.3), Inches(1.8), Inches(3.2), Inches(0.35), "关键结论", font_size=22, bold=True)
    add_bullet_list(
        slide,
        Inches(8.3),
        Inches(2.35),
        Inches(3.5),
        Inches(1.9),
        [
            "三类生长阶段均被成功识别",
            "株高与叶面积随阶段增长明显上升",
            "系统可自动输出结构化结果",
        ],
        font_size=16,
    )
    slide.shapes.add_picture(str(CHART_PATH), Inches(8.2), Inches(4.25), Inches(4.0), Inches(1.95))


def add_visual_slide(prs: Presentation, records: list[dict]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "5. 可视化演示", "Visualization")

    positions = [
        (Inches(0.7), Inches(1.6)),
        (Inches(4.5), Inches(1.6)),
        (Inches(8.3), Inches(1.6)),
    ]

    for record, (left, top) in zip(records, positions):
        add_panel(slide, left, top, Inches(3.2), Inches(4.8))
        image_path = Path(record["visualization"])
        slide.shapes.add_picture(str(image_path), left + Inches(0.12), top + Inches(0.12), Inches(2.96), Inches(3.2))
        add_textbox(slide, left + Inches(0.16), top + Inches(3.48), Inches(2.6), Inches(0.3), record["stage_cn"], font_size=18, bold=True)
        add_textbox(
            slide,
            left + Inches(0.16),
            top + Inches(3.9),
            Inches(2.7),
            Inches(0.6),
            f"株高：{record['height_cm']} cm\n叶面积：{record['leaf_area_cm2']} cm2",
            font_size=14,
            color=(74, 78, 64),
        )


def add_value_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "6. 系统价值", "Value")

    cards = [
        ("自动化", "降低人工巡检频次，缩短监测周期"),
        ("可量化", "统一输出株高、叶面积、生长阶段"),
        ("可视化", "结果图和报告可直接用于展示与归档"),
        ("可扩展", "后续可接入深度学习模型与真实业务流程"),
    ]

    for idx, (title, body) in enumerate(cards):
        left = Inches(0.9 + (idx % 2) * 6.0)
        top = Inches(1.8 + (idx // 2) * 2.25)
        add_panel(slide, left, top, Inches(5.4), Inches(1.7), fill=(255, 248, 238) if idx % 2 == 0 else (227, 239, 214))
        add_textbox(slide, left + Inches(0.25), top + Inches(0.22), Inches(2.5), Inches(0.35), title, font_size=22, bold=True)
        add_textbox(slide, left + Inches(0.25), top + Inches(0.75), Inches(4.7), Inches(0.6), body, font_size=16, color=(74, 78, 64))


def add_next_steps_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "7. 后续规划", "Next Steps")
    add_panel(slide, Inches(0.8), Inches(1.6), Inches(11.8), Inches(4.9))
    add_bullet_list(
        slide,
        Inches(1.15),
        Inches(2.0),
        Inches(10.8),
        Inches(3.8),
        [
            "接入 YOLOv8 或语义分割模型，提升复杂背景下的分割精度",
            "引入 CNN / Transformer 生长阶段分类器，替代规则阈值",
            "增加多时序样本对比、趋势分析和告警能力",
            "接入数据库与用户系统，形成长期监测平台",
            "将 Flask 演示版扩展为可部署的业务应用",
        ],
        font_size=20,
    )
    add_textbox(slide, Inches(0.95), Inches(6.72), Inches(4.0), Inches(0.25), "谢谢", font_size=26, bold=True, color=(74, 108, 66))


def main() -> None:
    records = load_records()
    build_summary_chart(records)
    presentation = create_presentation(records)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    presentation.save(OUTPUT_PPT)
    print(f"PPT generated: {OUTPUT_PPT}")


if __name__ == "__main__":
    main()
