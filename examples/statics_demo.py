
"""
挡土墙墙身自重及墙趾力矩演示
"""

from retaining_wall_ai.engines.statics.forces import (
    Point2D,
    Force2D,
    calculate_force,
)


def main():

    # 以下使用前面几何计算模块已经得到的结果
    area = 9.9
    unit_weight = 23.0

    centroid_x = 1.189
    centroid_y = 2.139

    # 墙身自重
    weight = area * unit_weight

    # 墙趾坐标
    toe = Point2D(
        x_m=0.0,
        y_m=0.0,
    )

    # 自重作用于截面形心，方向竖直向下
    wall_weight = Force2D(
        name="墙身自重",

        fx_kn_per_m=0.0,
        fy_kn_per_m=-weight,

        application_point=Point2D(
            x_m=centroid_x,
            y_m=centroid_y,
        ),
    )

    result = calculate_force(
        wall_weight,
        toe,
    )

    print("=" * 55)
    print("RetainingWall AI - 墙身自重及力矩计算")
    print("=" * 55)

    print("\n【墙身几何参数】")
    print(f"截面面积：{area:.3f} m²")
    print(f"材料重度：{unit_weight:.3f} kN/m³")

    print("\n【墙身自重】")
    print(f"墙身自重：{weight:.3f} kN/m")

    print("\n【自重作用点】")
    print(f"X坐标：{centroid_x:.3f} m")
    print(f"Y坐标：{centroid_y:.3f} m")

    print("\n【墙趾力矩】")
    print(
        f"自重对墙趾力矩："
        f"{result.moment_kn_m_per_m:.3f} kN·m/m"
    )

    print("\n说明：逆时针为正，顺时针为负。")
    print("=" * 55)


if __name__ == "__main__":
    main()
