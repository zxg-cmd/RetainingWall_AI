
"""
库仑主动土压力计算模块 V1.0

适用模型：
1. 均质无黏性土
2. 墙后填土为平面
3. 墙背为平面
4. 采用库仑平面滑裂面理论
5. 暂不考虑地下水、地震及附加荷载

角度定义：
alpha：墙背与水平面的夹角，竖直墙背为90°
beta：填土表面与水平面的夹角，向墙后上升为正
phi：土体内摩擦角
delta：墙土摩擦角

单位：
H：m
gamma：kN/m³
土压力系数：无量纲
土压力合力：kN/m
"""

from dataclasses import dataclass
from math import isfinite, radians, sin, sqrt


@dataclass(frozen=True)
class CoulombInput:
    """库仑主动土压力输入参数"""

    height_m: float
    soil_unit_weight_kn_m3: float
    friction_angle_deg: float

    wall_friction_angle_deg: float = 0.0
    wall_back_angle_deg: float = 90.0
    backfill_slope_deg: float = 0.0


@dataclass(frozen=True)
class CoulombResult:
    """库仑主动土压力计算结果"""

    active_coefficient: float
    resultant_kn_m: float

    height_m: float
    friction_angle_deg: float
    wall_friction_angle_deg: float
    wall_back_angle_deg: float
    backfill_slope_deg: float


def calculate_coulomb_active_pressure(
    data: CoulombInput,
) -> CoulombResult:
    """
    计算库仑主动土压力系数及合力大小。

    注意：
    返回的合力是库仑模型中的合力大小。
    本版本不计算水平、竖向分量及墙底力矩。
    """

    values = (
        data.height_m,
        data.soil_unit_weight_kn_m3,
        data.friction_angle_deg,
        data.wall_friction_angle_deg,
        data.wall_back_angle_deg,
        data.backfill_slope_deg,
    )

    if not all(isfinite(value) for value in values):
        raise ValueError("所有输入参数必须为有限数值。")

    H = data.height_m
    gamma = data.soil_unit_weight_kn_m3

    phi_deg = data.friction_angle_deg
    delta_deg = data.wall_friction_angle_deg
    alpha_deg = data.wall_back_angle_deg
    beta_deg = data.backfill_slope_deg

    if H <= 0:
        raise ValueError("墙高必须大于0。")

    if gamma <= 0:
        raise ValueError("土体重度必须大于0。")

    if not 0 < phi_deg < 90:
        raise ValueError("土体内摩擦角必须在0°和90°之间。")

    if delta_deg < 0 or delta_deg >= phi_deg:
        raise ValueError("墙土摩擦角必须满足0≤δ<φ。")

    if not 0 < alpha_deg <= 180:
        raise ValueError("墙背与水平面的夹角必须在0°至180°之间。")

    if beta_deg < 0 or beta_deg >= phi_deg:
        raise ValueError("本版本要求填土坡角满足0≤β<φ。")

    phi = radians(phi_deg)
    delta = radians(delta_deg)
    alpha = radians(alpha_deg)
    beta = radians(beta_deg)

    # 库仑主动土压力系数公式中的三角函数项
    sin_alpha_delta = sin(alpha - delta)
    sin_alpha_beta = sin(alpha + beta)
    sin_phi_delta = sin(phi + delta)
    sin_phi_beta = sin(phi - beta)

    if min(
        sin_alpha_delta,
        sin_alpha_beta,
        sin_phi_delta,
        sin_phi_beta,
    ) <= 1e-12:
        raise ValueError("当前角度组合不满足本模型的计算条件。")

    # 根号内的比值
    ratio = (
        sin_phi_delta * sin_phi_beta
        / (sin_alpha_delta * sin_alpha_beta)
    )

    if ratio < 0:
        raise ValueError("当前参数导致库仑公式根号内出现负值。")

    denominator_factor = (
        1.0 + sqrt(ratio)
    ) ** 2

    numerator = sin(alpha + phi) ** 2

    denominator = (
        sin(alpha) ** 2
        * sin_alpha_delta
        * denominator_factor
    )

    if denominator <= 1e-12:
        raise ValueError("库仑公式分母异常，请检查输入角度。")

    Ka = numerator / denominator

    if not isfinite(Ka) or Ka <= 0:
        raise ValueError("计算得到的主动土压力系数无效。")

    # 库仑主动土压力合力大小
    # H为墙背竖向高度
    resultant = 0.5 * Ka * gamma * H**2

    return CoulombResult(
        active_coefficient=Ka,
        resultant_kn_m=resultant,
        height_m=H,
        friction_angle_deg=phi_deg,
        wall_friction_angle_deg=delta_deg,
        wall_back_angle_deg=alpha_deg,
        backfill_slope_deg=beta_deg,
    )
