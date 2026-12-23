
"""
重力式挡土墙墙身自重计算模块

功能：
1. 调用墙身几何模块计算截面面积、形心和自重。
2. 将墙身自重转换为二维竖向力。
3. 计算墙身自重对指定参考点的力矩。

坐标约定：
X轴向右为正
Y轴向上为正
逆时针力矩为正

单位：
力：kN/m
坐标：m
力矩：kN·m/m
"""

from dataclasses import dataclass

from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
    GeometryResult,
    calculate_gravity_wall_geometry,
)

from retaining_wall_ai.engines.statics.forces import (
    Point2D,
    Force2D,
    ForceResult,
    calculate_force,
)


@dataclass(frozen=True)
class WallWeightResult:
    """墙身自重计算结果"""

    geometry: GeometryResult
    force: Force2D
    force_result: ForceResult


def calculate_wall_weight(
    wall: GravityWallInput,
    reference_point: Point2D = Point2D(0.0, 0.0),
) -> WallWeightResult:
    """
    自动计算墙身几何、自重及自重对参考点的力矩。

    默认参考点为墙趾，即坐标原点 (0, 0)。
    """

    # 第一步：计算墙身几何特征
    geometry = calculate_gravity_wall_geometry(wall)

    # 第二步：建立墙身自重力
    # 重力方向竖直向下，因此 fy 为负值
    weight_force = Force2D(
        name="墙身自重",
        fx_kn_per_m=0.0,
        fy_kn_per_m=-geometry.weight_kn_per_m,
        application_point=Point2D(
            x_m=geometry.centroid_x_m,
            y_m=geometry.centroid_y_m,
        ),
    )

    # 第三步：计算墙身自重对参考点的力矩
    force_result = calculate_force(
        force=weight_force,
        reference_point=reference_point,
    )

    return WallWeightResult(
        geometry=geometry,
        force=weight_force,
        force_result=force_result,
    )
