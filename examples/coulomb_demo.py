
from retaining_wall_ai.engines.coulomb.coulomb import (
    CoulombInput,
    calculate_coulomb_active_pressure,
)


def main():

    # 测试一：竖直光滑墙背、水平填土
    # 用于验证库仑模型与朗肯模型的一致性
    data = CoulombInput(
        height_m=5.5,
        soil_unit_weight_kn_m3=18.0,
        friction_angle_deg=30.0,
        wall_friction_angle_deg=0.0,
        wall_back_angle_deg=90.0,
        backfill_slope_deg=0.0,
    )

    result = calculate_coulomb_active_pressure(data)

    print("=" * 55)
    print("RetainingWall AI - 库仑主动土压力计算")
    print("=" * 55)

    print("\n【输入参数】")
    print(f"墙高：{data.height_m:.3f} m")
    print(f"土体重度：{data.soil_unit_weight_kn_m3:.3f} kN/m³")
    print(f"土体内摩擦角：{data.friction_angle_deg:.3f}°")
    print(f"墙土摩擦角：{data.wall_friction_angle_deg:.3f}°")
    print(f"墙背与水平夹角：{data.wall_back_angle_deg:.3f}°")
    print(f"填土坡角：{data.backfill_slope_deg:.3f}°")

    print("\n【计算结果】")
    print(
        f"库仑主动土压力系数 Ka："
        f"{result.active_coefficient:.6f}"
    )

    print(
        f"库仑主动土压力合力："
        f"{result.resultant_kn_m:.3f} kN/m"
    )

    print("\n【模型适用范围】")
    print("均质无黏性土、平面墙背、平面填土。")
    print("本次不考虑地下水、地震及附加荷载。")
    print("本版本尚未计算土压力分量和墙底力矩。")

    print("=" * 55)


if __name__ == "__main__":
    main()
