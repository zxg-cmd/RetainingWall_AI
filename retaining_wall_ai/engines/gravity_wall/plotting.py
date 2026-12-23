
"""
重力式挡土墙截面绘图模块 V2

改进：
1. 顶点只显示编号，避免坐标文字重叠
2. 计算信息独立放在右侧
3. 图例移出截面区域
4. 优化尺寸标注的位置
"""

from pathlib import Path

import matplotlib.pyplot as plt

from .geometry import GravityWallInput, GeometryResult


def plot_gravity_wall(
    wall: GravityWallInput,
    result: GeometryResult,
    output_path: str = "outputs/gravity_wall_section.png",
):
    """绘制重力式挡土墙墙身截面图"""

    plt.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "SimHei",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False

    # 创建画布，右侧预留信息展示区域
    fig, ax = plt.subplots(figsize=(12, 7))

    fig.subplots_adjust(
        left=0.12,
        right=0.68,
        top=0.87,
        bottom=0.16,
    )

    points = result.points

    x_values = [p[0] for p in points]
    y_values = [p[1] for p in points]

    x_closed = x_values + [x_values[0]]
    y_closed = y_values + [y_values[0]]

    # 绘制墙身
    ax.fill(
        x_closed,
        y_closed,
        alpha=0.30,
        label="挡土墙墙身",
    )

    ax.plot(
        x_closed,
        y_closed,
        linewidth=2,
        label="墙身轮廓",
    )

    # 标记顶点：只显示编号，坐标统一放在右侧
    offsets = [
        (10, 12),     # P1
        (10, 12),     # P2
        (12, -24),    # P3
        (-12, 16),    # P4
    ]

    for index, (x, y) in enumerate(points, start=1):
        ax.scatter(x, y, s=45, zorder=3)

        dx, dy = offsets[index - 1]

        ax.annotate(
            f"P{index}",
            (x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=10,
            ha="right" if dx < 0 else "left",
        )

    # 截面形心
    ax.scatter(
        result.centroid_x_m,
        result.centroid_y_m,
        marker="x",
        s=110,
        linewidths=2,
        label="截面形心 G",
    )

    ax.annotate(
        "G",
        (result.centroid_x_m, result.centroid_y_m),
        xytext=(8, -18),
        textcoords="offset points",
        fontsize=11,
    )

    # 墙底宽度标注
    dimension_y = -0.55

    ax.annotate(
        "",
        xy=(wall.base_width_m, dimension_y),
        xytext=(0, dimension_y),
        arrowprops={"arrowstyle": "<->"},
    )

    ax.text(
        wall.base_width_m / 2,
        dimension_y - 0.18,
        f"墙底宽度 {wall.base_width_m:.2f} m",
        ha="center",
        va="top",
        fontsize=10,
    )

    ax.plot(
        [0, 0],
        [0, dimension_y],
        linestyle="--",
        linewidth=0.8,
    )

    ax.plot(
        [wall.base_width_m, wall.base_width_m],
        [0, dimension_y],
        linestyle="--",
        linewidth=0.8,
    )

    # 墙高标注
    dimension_x = -0.45

    ax.annotate(
        "",
        xy=(dimension_x, wall.height_m),
        xytext=(dimension_x, 0),
        arrowprops={"arrowstyle": "<->"},
    )

    ax.text(
        dimension_x - 0.12,
        wall.height_m / 2,
        f"墙高 {wall.height_m:.2f} m",
        ha="right",
        va="center",
        rotation=90,
        fontsize=10,
    )

    ax.plot(
        [dimension_x, 0],
        [0, 0],
        linestyle="--",
        linewidth=0.8,
    )

    ax.plot(
        [dimension_x, wall.front_offset_m],
        [wall.height_m, wall.height_m],
        linestyle="--",
        linewidth=0.8,
    )

    # 墙顶宽度标注
    top_left = wall.front_offset_m
    top_right = wall.base_width_m - result.rear_offset_m

    top_dimension_y = wall.height_m + 0.45

    ax.annotate(
        "",
        xy=(top_right, top_dimension_y),
        xytext=(top_left, top_dimension_y),
        arrowprops={"arrowstyle": "<->"},
    )

    ax.text(
        (top_left + top_right) / 2,
        top_dimension_y + 0.12,
        f"墙顶宽度 {wall.top_width_m:.2f} m",
        ha="center",
        va="bottom",
        fontsize=10,
    )

    ax.plot(
        [top_left, top_left],
        [wall.height_m, top_dimension_y],
        linestyle="--",
        linewidth=0.8,
    )

    ax.plot(
        [top_right, top_right],
        [wall.height_m, top_dimension_y],
        linestyle="--",
        linewidth=0.8,
    )

    # 图形标题及坐标轴
    ax.set_title(
        "重力式挡土墙墙身截面示意图",
        fontsize=15,
        pad=15,
    )

    ax.set_xlabel("水平距离 x / m", fontsize=11)
    ax.set_ylabel("竖向高度 y / m", fontsize=11)

    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, linestyle=":", alpha=0.6)

    ax.set_xlim(-0.9, wall.base_width_m + 0.5)
    ax.set_ylim(-1.0, wall.height_m + 1.0)

    # 右侧信息面板
    coordinate_text = "\n".join(
        f"P{i}: ({x:.2f}, {y:.2f}) m"
        for i, (x, y) in enumerate(points, start=1)
    )

    info = (
        "【输入参数】\n"
        f"墙身高度：{wall.height_m:.3f} m\n"
        f"墙底宽度：{wall.base_width_m:.3f} m\n"
        f"墙顶宽度：{wall.top_width_m:.3f} m\n"
        f"墙面偏移：{wall.front_offset_m:.3f} m\n"
        f"材料重度：{wall.unit_weight_kn_m3:.3f} kN/m³\n\n"
        "【几何计算结果】\n"
        f"墙背水平偏移：{result.rear_offset_m:.3f} m\n"
        f"截面面积：{result.area_m2:.3f} m²\n"
        f"形心X：{result.centroid_x_m:.3f} m\n"
        f"形心Y：{result.centroid_y_m:.3f} m\n"
        f"每延米自重：{result.weight_kn_per_m:.3f} kN/m\n\n"
        "【截面顶点坐标】\n"
        f"{coordinate_text}"
    )

    fig.text(
        0.73,
        0.90,
        info,
        ha="left",
        va="top",
        fontsize=10,
        linespacing=1.6,
        bbox={
            "boxstyle": "round,pad=0.8",
            "facecolor": "lightblue",
            "alpha": 0.18,
        },
    )

    # 图例放在右侧信息区域下方
    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.05, 0.40),
        fontsize=10,
    )

    # 自动保存图片
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_file,
        dpi=250,
        bbox_inches="tight",
    )

    plt.close(fig)

    return output_file.resolve()
