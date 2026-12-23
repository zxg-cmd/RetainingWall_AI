
"""
朗肯主动土压力计算模块 V1.0

适用条件：
1. 竖直墙背
2. 光滑墙背，墙土摩擦角为0
3. 墙后填土水平
4. 无黏性土
5. 暂不考虑地下水
6. 支持墙顶均布附加荷载

单位：
H：m
gamma：kN/m³
phi：度
q：kPa
土压力强度：kPa
土压力合力：kN/m
力矩：kN·m/m
"""

from dataclasses import dataclass
from math import isfinite, radians, sin


@dataclass(frozen=True)
class RankineInput:
    """朗肯主动土压力输入参数"""

    height_m: float
    soil_unit_weight_kn_m3: float
    friction_angle_deg: float
    surcharge_kpa: float = 0.0


@dataclass(frozen=True)
class RankineResult:
    """朗肯主动土压力计算结果"""

    active_coefficient: float

    soil_pressure_top_kpa: float
    soil_pressure_bottom_kpa: float

    surcharge_pressure_kpa: float
    total_pressure_top_kpa: float
    total_pressure_bottom_kpa: float

    soil_resultant_kn_m: float
    surcharge_resultant_kn_m: float
    total_resultant_kn_m: float

    soil_application_height_m: float
    surcharge_application_height_m: float
    total_application_height_m: float

    total_moment_kn_m_per_m: float


def calculate_rankine_active_pressure(
    data: RankineInput,
) -> RankineResult:
    """
    计算朗肯主动土压力。

    坐标约定：
    z = 0：墙顶
    z = H：墙底

    作用点高度：
    从墙底向上计算。
    """

    values = (
        data.height_m,
        data.soil_unit_weight_kn_m3,
        data.friction_angle_deg,
        data.surcharge_kpa,
    )

    if not all(isfinite(value) for value in values):
        raise ValueError("输入参数必须为有限数值。")

    if data.height_m <= 0:
        raise ValueError("墙高必须大于0。")

    if data.soil_unit_weight_kn_m3 <= 0:
        raise ValueError("土体重度必须大于0。")

    if not 0 < data.friction_angle_deg < 90:
        raise ValueError("内摩擦角必须在0°和90°之间。")

    if data.surcharge_kpa < 0:
        raise ValueError("均布附加荷载不能为负数。")

    H = data.height_m
    gamma = data.soil_unit_weight_kn_m3
    phi = radians(data.friction_angle_deg)
    q = data.surcharge_kpa

    # 朗肯主动土压力系数
    sin_phi = sin(phi)

    Ka = (1 - sin_phi) / (1 + sin_phi)

    # 土体自重产生的土压力
    soil_top = 0.0
    soil_bottom = Ka * gamma * H

    soil_resultant = 0.5 * Ka * gamma * H**2
    soil_height = H / 3.0

    # 墙顶均布附加荷载产生的土压力
    surcharge_pressure = Ka * q

    surcharge_resultant = surcharge_pressure * H
    surcharge_height = H / 2.0

    # 合并计算
    total_top = soil_top + surcharge_pressure
    total_bottom = soil_bottom + surcharge_pressure

    total_resultant = soil_resultant + surcharge_resultant

    # 对墙底取矩
    total_moment = (
        soil_resultant * soil_height
        + surcharge_resultant * surcharge_height
    )

    # 合力作用点距墙底的高度
    if total_resultant > 0:
        total_height = total_moment / total_resultant
    else:
        total_height = 0.0

    return RankineResult(
        active_coefficient=Ka,

        soil_pressure_top_kpa=soil_top,
        soil_pressure_bottom_kpa=soil_bottom,

        surcharge_pressure_kpa=surcharge_pressure,
        total_pressure_top_kpa=total_top,
        total_pressure_bottom_kpa=total_bottom,

        soil_resultant_kn_m=soil_resultant,
        surcharge_resultant_kn_m=surcharge_resultant,
        total_resultant_kn_m=total_resultant,

        soil_application_height_m=soil_height,
        surcharge_application_height_m=surcharge_height,
        total_application_height_m=total_height,

        total_moment_kn_m_per_m=total_moment,
    )
