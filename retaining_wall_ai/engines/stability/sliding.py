
"""
挡土墙抗滑稳定验算模块 V1.1

模型假设：
1. 仅考虑基底摩擦阻力；
2. 不考虑基底黏着力；
3. 不考虑墙前被动土压力；
4. 基底法向力和水平滑动力均采用非负数输入；
5. 单位按每延米挡土墙计算。

单位：
力：kN/m
角度：度
安全系数：无量纲
"""

from dataclasses import dataclass
from math import inf, isfinite, radians, tan


@dataclass(frozen=True)
class SlidingInput:
    """抗滑验算输入参数。"""

    normal_force_kn_per_m: float
    horizontal_force_kn_per_m: float
    base_friction_angle_deg: float


@dataclass(frozen=True)
class SlidingResult:
    """抗滑验算结果。"""

    normal_force_kn_per_m: float
    horizontal_force_kn_per_m: float
    friction_resistance_kn_per_m: float
    sliding_safety_factor: float


def calculate_sliding_stability(
    data: SlidingInput,
) -> SlidingResult:
    """
    计算挡土墙基底抗滑安全系数。

    抗滑阻力：
        R = N * tan(delta)

    抗滑安全系数：
        FS = R / H

    当水平滑动力为零时，安全系数返回正无穷大。
    """

    values = (
        data.normal_force_kn_per_m,
        data.horizontal_force_kn_per_m,
        data.base_friction_angle_deg,
    )

    if not all(isfinite(v) for v in values):
        raise ValueError("所有输入参数必须为有限数值。")

    normal_force = data.normal_force_kn_per_m
    horizontal_force = data.horizontal_force_kn_per_m
    friction_angle = data.base_friction_angle_deg

    if normal_force < 0:
        raise ValueError("基底法向力不能为负值。")

    if horizontal_force < 0:
        raise ValueError("水平滑动力不能为负值。")

    if not 0 <= friction_angle < 90:
        raise ValueError("基底摩擦角必须在 0 到 90 度之间。")

    # 计算基底摩擦阻力
    friction_resistance = (
        normal_force * tan(radians(friction_angle))
    )

    # 计算抗滑安全系数
    if horizontal_force == 0:
        safety_factor = inf
    else:
        safety_factor = (
            friction_resistance / horizontal_force
        )

    return SlidingResult(
        normal_force_kn_per_m=normal_force,
        horizontal_force_kn_per_m=horizontal_force,
        friction_resistance_kn_per_m=friction_resistance,
        sliding_safety_factor=safety_factor,
    )
