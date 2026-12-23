
"""
Rankine 主动土压力与墙身自重整合演示
"""

from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
)

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
)

from retaining_wall_ai.engines.statics.rankine_force import (
    calculate_rankine_wall_system,
)


# --------------------------------------------------
# 1. 墙身参数
# --------------------------------------------------

wall = GravityWallInput(
    height_m=5.5,
    base_width_m=3.0,
    top_width_m=2.6,
    front_offset_m=0.4,
    unit_weight_kn_m3=23.0,
)


# --------------------------------------------------
# 2. 土体参数
# --------------------------------------------------

earth_pressure = RankineInput(
    height_m=5.5,
    soil_unit_weight_kn_m3=18.0,
    friction_angle_deg=30.0,
    surcharge_kpa=10.0,
)


# --------------------------------------------------
# 3. 自动整合计算
# --------------------------------------------------

result = calculate_rankine_wall_system(
    wall=wall,
    earth_pressure=earth_pressure,
    rankine_assumptions_confirmed=True,
)


# --------------------------------------------------
# 4. 输出墙身几何
# --------------------------------------------------

print("\n========== 墙身几何 ==========")

print(
    f"截面面积："
    f"{result.geometry.area_m2:.3f} m²"
)

print(
    f"墙身自重："
    f"{result.geometry.weight_kn_per_m:.3f} kN/m"
)

print(
    f"形心 X："
    f"{result.geometry.centroid_x_m:.4f} m"
)

print(
    f"形心 Y："
    f"{result.geometry.centroid_y_m:.4f} m"
)


# --------------------------------------------------
# 5. 输出 Rankine 土压力
# --------------------------------------------------

print("\n========== Rankine 主动土压力 ==========")

print(
    f"主动土压力系数 Ka："
    f"{result.earth_pressure.active_coefficient:.4f}"
)

print(
    f"土压力合力："
    f"{result.earth_pressure.total_resultant_kn_m:.3f} kN/m"
)

print(
    f"土压力作用高度："
    f"{result.earth_pressure.total_application_height_m:.3f} m"
)


# --------------------------------------------------
# 6. 输出土压力二维力
# --------------------------------------------------

print("\n========== 土压力二维力 ==========")

print(
    f"Fx："
    f"{result.earth_pressure_force.fx_kn_per_m:.3f} kN/m"
)

print(
    f"Fy："
    f"{result.earth_pressure_force.fy_kn_per_m:.3f} kN/m"
)

print(
    f"对墙趾力矩："
    f"{result.earth_pressure_force_result.moment_kn_m_per_m:.3f} kN·m/m"
)


# --------------------------------------------------
# 7. 输出整体静力结果
# --------------------------------------------------

print("\n========== 整体静力结果 ==========")

print(
    f"总水平力："
    f"{result.force_system.total_fx_kn_per_m:.3f} kN/m"
)

print(
    f"总竖向力："
    f"{result.force_system.total_fy_kn_per_m:.3f} kN/m"
)

print(
    f"总合力："
    f"{result.force_system.resultant_kn_per_m:.3f} kN/m"
)

print(
    f"对墙趾总力矩："
    f"{result.force_system.total_moment_kn_m_per_m:.3f} kN·m/m"
)


# --------------------------------------------------
# 8. 输出模型适用条件
# --------------------------------------------------

print("\n========== 模型适用条件 ==========")

print(result.assumptions_note)
