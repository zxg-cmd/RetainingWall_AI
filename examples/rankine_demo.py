
"""
朗肯主动土压力计算测试程序
"""

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
    calculate_rankine_active_pressure,
)


def main():

    # 以下为程序验证用假设参数，不是实际工程地质参数
    data = RankineInput(
        height_m=5.5,
        soil_unit_weight_kn_m3=18.0,
        friction_angle_deg=30.0,
        surcharge_kpa=10.0,
    )

    result = calculate_rankine_active_pressure(data)

    print("=" * 55)
    print("RetainingWall AI - 朗肯主动土压力计算")
    print("=" * 55)

    print("\n【输入参数】")
    print(f"墙高：{data.height_m:.3f} m")
    print(f"土体重度：{data.soil_unit_weight_kn_m3:.3f} kN/m³")
    print(f"土体内摩擦角：{data.friction_angle_deg:.3f}°")
    print(f"墙顶均布荷载：{data.surcharge_kpa:.3f} kPa")

    print("\n【土压力系数】")
    print(f"主动土压力系数 Ka：{result.active_coefficient:.6f}")

    print("\n【土压力强度】")
    print(
        f"自重土压力：墙顶 {result.soil_pressure_top_kpa:.3f} kPa"
        f"；墙底 {result.soil_pressure_bottom_kpa:.3f} kPa"
    )

    print(
        f"附加荷载土压力：{result.surcharge_pressure_kpa:.3f} kPa"
    )

    print(
        f"总土压力：墙顶 {result.total_pressure_top_kpa:.3f} kPa"
        f"；墙底 {result.total_pressure_bottom_kpa:.3f} kPa"
    )

    print("\n【土压力合力】")
    print(
        f"自重土压力合力："
        f"{result.soil_resultant_kn_m:.3f} kN/m"
    )

    print(
        f"附加荷载土压力合力："
        f"{result.surcharge_resultant_kn_m:.3f} kN/m"
    )

    print(
        f"总主动土压力："
        f"{result.total_resultant_kn_m:.3f} kN/m"
    )

    print("\n【作用点及力矩】")
    print(
        f"自重土压力作用点距墙底："
        f"{result.soil_application_height_m:.3f} m"
    )

    print(
        f"附加荷载作用点距墙底："
        f"{result.surcharge_application_height_m:.3f} m"
    )

    print(
        f"总合力作用点距墙底："
        f"{result.total_application_height_m:.3f} m"
    )

    print(
        f"对墙底的总力矩："
        f"{result.total_moment_kn_m_per_m:.3f} kN·m/m"
    )

    print("\n注意：本程序仅适用于代码开头列明的朗肯模型条件。")
    print("=" * 55)


if __name__ == "__main__":
    main()
