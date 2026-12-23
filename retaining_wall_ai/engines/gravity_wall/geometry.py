
"""
重力式挡土墙几何计算模块
第一版：规则梯形墙身截面
单位：m、m²、kN/m³、kN/m

说明：
1. 坐标原点位于墙身底面外侧墙趾。
2. x轴向墙背方向，y轴竖直向上。
3. 本模块只计算墙身，不包含基础、凸榫、压顶和排水构造。
"""

from dataclasses import dataclass
from math import isfinite
from typing import Tuple


Point = Tuple[float, float]


@dataclass(frozen=True)
class GravityWallInput:
    """重力式挡土墙几何输入参数"""

    height_m: float
    base_width_m: float
    top_width_m: float
    front_offset_m: float
    unit_weight_kn_m3: float


@dataclass(frozen=True)
class GeometryResult:
    """挡土墙几何计算结果"""

    points: tuple[Point, ...]
    rear_offset_m: float
    area_m2: float
    centroid_x_m: float
    centroid_y_m: float
    weight_kn_per_m: float


def polygon_area_centroid(points: tuple[Point, ...]) -> tuple[float, float, float]:
    """采用鞋带公式计算多边形面积和形心坐标"""

    if len(points) < 3:
        raise ValueError("多边形至少需要三个顶点。")

    cross_sum = 0.0
    cx_sum = 0.0
    cy_sum = 0.0

    for i in range(len(points)):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % len(points)]

        cross = x1 * y2 - x2 * y1

        cross_sum += cross
        cx_sum += (x1 + x2) * cross
        cy_sum += (y1 + y2) * cross

    if cross_sum <= 1e-12:
        raise ValueError("截面面积异常，请检查顶点坐标顺序和几何参数。")

    area = cross_sum / 2.0
    centroid_x = cx_sum / (3.0 * cross_sum)
    centroid_y = cy_sum / (3.0 * cross_sum)

    return area, centroid_x, centroid_y


def calculate_gravity_wall_geometry(
    wall: GravityWallInput
) -> GeometryResult:
    """计算梯形墙身截面的几何特征和每延米自重"""

    values = (
        wall.height_m,
        wall.base_width_m,
        wall.top_width_m,
        wall.front_offset_m,
        wall.unit_weight_kn_m3,
    )

    if not all(isfinite(value) for value in values):
        raise ValueError("输入参数必须为有限数值。")

    if wall.height_m <= 0:
        raise ValueError("墙身高度必须大于0。")

    if wall.base_width_m <= 0 or wall.top_width_m <= 0:
        raise ValueError("墙底宽度和墙顶宽度必须大于0。")

    if wall.unit_weight_kn_m3 <= 0:
        raise ValueError("墙体材料重度必须大于0。")

    if wall.front_offset_m < 0:
        raise ValueError("墙面水平偏移量不能为负数。")

    # 根据底宽、顶宽和墙面偏移量计算墙背偏移量
    rear_offset = (
        wall.base_width_m
        - wall.top_width_m
        - wall.front_offset_m
    )

    if rear_offset < -1e-9:
        raise ValueError(
            "几何参数不合理：墙面偏移量与墙顶宽度之和"
            "不能大于墙底宽度。"
        )

    rear_offset = max(0.0, rear_offset)

    # 墙身截面四个顶点，按逆时针方向排列
    points = (
        (0.0, 0.0),
        (wall.base_width_m, 0.0),
        (wall.base_width_m - rear_offset, wall.height_m),
        (wall.front_offset_m, wall.height_m),
    )

    area, cx, cy = polygon_area_centroid(points)

    # 每延米墙身自重：截面面积 × 材料重度 × 1m
    weight = area * wall.unit_weight_kn_m3

    return GeometryResult(
        points=points,
        rear_offset_m=rear_offset,
        area_m2=area,
        centroid_x_m=cx,
        centroid_y_m=cy,
        weight_kn_per_m=weight,
    )
