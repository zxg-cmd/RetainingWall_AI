
from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
    calculate_gravity_wall_geometry,
)


def main():
    print("=" * 50)
    print("RetainingWall AI - 重力式挡土墙几何计算演示")
    print("=" * 50)

    # 以下仅为程序功能测试参数，不是实际工程设计尺寸
    wall = GravityWallInput(
        height_m=5.5,
        base_width_m=3.0,
        top_width_m=0.6,
        front_offset_m=0.4,
        unit_weight_kn_m3=23.0,
    )

    result = calculate_gravity_wall_geometry(wall)

    print("\n【输入参数】")
    print(f"墙身高度：{wall.height_m:.3f} m")
    print(f"墙底宽度：{wall.base_width_m:.3f} m")
    print(f"墙顶宽度：{wall.top_width_m:.3f} m")
    print(f"墙面水平偏移：{wall.front_offset_m:.3f} m")
    print(f"墙体材料重度：{wall.unit_weight_kn_m3:.3f} kN/m³")

    print("\n【截面顶点坐标】")
    for index, point in enumerate(result.points, start=1):
        print(f"P{index}: x={point[0]:.3f} m, y={point[1]:.3f} m")

    print("\n【计算结果】")
    print(f"墙背水平偏移：{result.rear_offset_m:.3f} m")
    print(f"墙身截面面积：{result.area_m2:.3f} m²")
    print(f"形心X坐标：{result.centroid_x_m:.3f} m")
    print(f"形心Y坐标：{result.centroid_y_m:.3f} m")
    print(f"每延米墙身自重：{result.weight_kn_per_m:.3f} kN/m")

    print("\n注意：当前仅为墙身几何演示，不能作为工程设计计算书。")
    print("=" * 50)


if __name__ == "__main__":
    main()
