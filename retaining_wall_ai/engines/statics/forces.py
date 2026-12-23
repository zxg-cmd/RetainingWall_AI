
"""
挡土墙二维静力计算模块 V1.0

坐标：
X轴向右为正
Y轴向上为正

力矩：
逆时针为正

单位：
力：kN/m
坐标：m
力矩：kN·m/m
"""

from dataclasses import dataclass
from math import hypot, isfinite


@dataclass(frozen=True)
class Point2D:
    """二维坐标"""

    x_m: float
    y_m: float


@dataclass(frozen=True)
class Force2D:
    """作用于指定位置的二维力"""

    name: str

    fx_kn_per_m: float
    fy_kn_per_m: float

    application_point: Point2D


@dataclass(frozen=True)
class ForceResult:
    """单个力的计算结果"""

    name: str

    fx_kn_per_m: float
    fy_kn_per_m: float

    magnitude_kn_per_m: float

    moment_kn_m_per_m: float


@dataclass(frozen=True)
class ForceSystemResult:
    """多个力的汇总结果"""

    total_fx_kn_per_m: float
    total_fy_kn_per_m: float

    resultant_kn_per_m: float

    total_moment_kn_m_per_m: float

    horizontal_direction: str
    vertical_direction: str


def calculate_force(
    force: Force2D,
    reference_point: Point2D,
) -> ForceResult:
    """计算单个力对参考点的力矩"""

    values = (
        force.fx_kn_per_m,
        force.fy_kn_per_m,
        force.application_point.x_m,
        force.application_point.y_m,
        reference_point.x_m,
        reference_point.y_m,
    )

    if not all(isfinite(v) for v in values):
        raise ValueError("力和坐标必须为有限数值。")

    fx = force.fx_kn_per_m
    fy = force.fy_kn_per_m

    dx = force.application_point.x_m - reference_point.x_m
    dy = force.application_point.y_m - reference_point.y_m

    # 二维叉积：r × F
    moment = dx * fy - dy * fx

    magnitude = hypot(fx, fy)

    return ForceResult(
        name=force.name,
        fx_kn_per_m=fx,
        fy_kn_per_m=fy,
        magnitude_kn_per_m=magnitude,
        moment_kn_m_per_m=moment,
    )


def calculate_force_system(
    forces: list[Force2D],
    reference_point: Point2D,
) -> ForceSystemResult:
    """计算多个力的合力及对参考点的总力矩"""

    if not forces:
        raise ValueError("力的集合不能为空。")

    results = [
        calculate_force(force, reference_point)
        for force in forces
    ]

    total_fx = sum(r.fx_kn_per_m for r in results)
    total_fy = sum(r.fy_kn_per_m for r in results)

    total_moment = sum(
        r.moment_kn_m_per_m for r in results
    )

    resultant = hypot(total_fx, total_fy)

    if total_fx > 1e-9:
        horizontal_direction = "向右"
    elif total_fx < -1e-9:
        horizontal_direction = "向左"
    else:
        horizontal_direction = "无水平合力"

    if total_fy > 1e-9:
        vertical_direction = "向上"
    elif total_fy < -1e-9:
        vertical_direction = "向下"
    else:
        vertical_direction = "无竖向合力"

    return ForceSystemResult(
        total_fx_kn_per_m=total_fx,
        total_fy_kn_per_m=total_fy,
        resultant_kn_per_m=resultant,
        total_moment_kn_m_per_m=total_moment,
        horizontal_direction=horizontal_direction,
        vertical_direction=vertical_direction,
    )
