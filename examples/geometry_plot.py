
from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
    calculate_gravity_wall_geometry,
)

from retaining_wall_ai.engines.gravity_wall.plotting import (
    plot_gravity_wall,
)


def main():

    # 示例参数，仅用于程序测试，不代表实际工程设计
    wall = GravityWallInput(
        height_m=5.5,
        base_width_m=3.0,
        top_width_m=0.6,
        front_offset_m=0.4,
        unit_weight_kn_m3=23.0,
    )

    # 第一步：计算挡土墙几何参数
    result = calculate_gravity_wall_geometry(wall)

    # 第二步：绘制截面
    image_path = plot_gravity_wall(
        wall,
        result,
        "outputs/gravity_wall_section.png",
    )

    print("=" * 50)
    print("RetainingWall AI - 截面绘图完成")
    print("=" * 50)

    print(f"截面面积：{result.area_m2:.3f} m²")
    print(f"形心坐标：({result.centroid_x_m:.3f}, "
          f"{result.centroid_y_m:.3f}) m")
    print(f"每延米自重：{result.weight_kn_per_m:.3f} kN/m")

    print("\n截面图已经保存：")
    print(image_path)


if __name__ == "__main__":
    main()
