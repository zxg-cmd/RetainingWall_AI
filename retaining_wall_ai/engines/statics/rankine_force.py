
"""
Rankine 朗肯主动土压力与挡土墙静力整合模块

V1.0

功能：
1. 自动计算墙身几何及自重。
2. 自动计算 Rankine 主动土压力。
3. 将主动土压力转换为二维水平力。
4. 将墙身自重与主动土压力组合。
5. 计算合力及其对指定参考点的总力矩。

坐标约定：
X轴向右为正
Y轴向上为正
逆时针力矩为正

单位：
力：kN/m
坐标：m
力矩：kN·m/m

模型适用条件：
1. 竖直墙背。
2. 光滑墙背。
3. 水平墙后填土。
4. 无黏性土。
5. 不考虑地下水。
6. 不考虑地震作用。
7. 支持 RankineInput 中定义的墙顶均布附加荷载。

注意：
本模块只适用于上述 Rankine 模型条件。
不适用于当前版本的倾斜墙背。
"""

from dataclasses import dataclass

from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
    GeometryResult,
)

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
    RankineResult,
    calculate_rankine_active_pressure,
)

from retaining_wall_ai.engines.statics.forces import (
    Point2D,
    Force2D,
    ForceResult,
    ForceSystemResult,
    calculate_force,
    calculate_force_system,
)

from retaining_wall_ai.engines.statics.wall_weight import (
    WallWeightResult,
    calculate_wall_weight,
)


@dataclass(frozen=True)
class RankineWallSystemResult:
    """Rankine 土压力与墙身自重整合结果"""

    geometry: GeometryResult

    wall_weight: WallWeightResult

    earth_pressure: RankineResult

    earth_pressure_force: Force2D

    earth_pressure_force_result: ForceResult

    force_system: ForceSystemResult

    assumptions_note: str


def calculate_rankine_wall_system(
    wall: GravityWallInput,
    earth_pressure: RankineInput,
    *,
    rankine_assumptions_confirmed: bool,
    reference_point: Point2D = Point2D(0.0, 0.0),
) -> RankineWallSystemResult:
    """
    整合墙身自重与 Rankine 主动土压力。

    参数：
    wall:
        挡土墙几何及墙体材料参数。

    earth_pressure:
        Rankine 主动土压力输入参数。

    rankine_assumptions_confirmed:
        调用者必须明确确认 Rankine 模型适用条件。

    reference_point:
        计算合力矩的参考点，默认墙趾 (0, 0)。

    返回：
        墙身几何、自重、土压力、土压力二维力、
        单力力矩以及整体力系结果。
    """

    # --------------------------------------------------
    # 1. 检查输入类型
    # --------------------------------------------------

    if not isinstance(wall, GravityWallInput):
        raise TypeError("wall 必须为 GravityWallInput 类型。")

    if not isinstance(earth_pressure, RankineInput):
        raise TypeError("earth_pressure 必须为 RankineInput 类型。")

    if not isinstance(rankine_assumptions_confirmed, bool):
        raise TypeError(
            "rankine_assumptions_confirmed 必须为 bool 类型。"
        )

    if not rankine_assumptions_confirmed:
        raise ValueError(
            "必须确认 Rankine 模型适用条件后才能进行计算。"
        )

    # --------------------------------------------------
    # 2. 计算墙身几何和自重
    # --------------------------------------------------

    wall_weight = calculate_wall_weight(
        wall=wall,
        reference_point=reference_point,
    )

    geometry = wall_weight.geometry

    # --------------------------------------------------
    # 3. 检查 Rankine 模型的几何适用条件
    # --------------------------------------------------

    if geometry.rear_offset_m > 1e-9:
        raise ValueError(
            "当前 Rankine 模型仅适用于竖直墙背。"
            f"当前墙背水平偏移量为 "
            f"{geometry.rear_offset_m:.6f} m。"
            "请勿将倾斜墙背直接按竖直墙背计算。"
        )

    # --------------------------------------------------
    # 4. 检查墙高是否一致
    # --------------------------------------------------

    if abs(
        wall.height_m - earth_pressure.height_m
    ) > 1e-9:
        raise ValueError(
            "墙身几何高度与 Rankine 土压力计算高度不一致。"
        )

    # --------------------------------------------------
    # 5. 计算 Rankine 主动土压力
    # --------------------------------------------------

    pressure_result = calculate_rankine_active_pressure(
        earth_pressure
    )

    # --------------------------------------------------
    # 6. 将 Rankine 合力转换为二维水平力
    # --------------------------------------------------

    # Rankine 主动土压力水平向左
    # 因此 fx 为负值，fy 为 0
    #
    # 竖直墙背的位置：
    # x = 墙底宽度
    #
    # 合力作用高度：
    # 从墙底向上计算

    earth_pressure_force = Force2D(
        name="Rankine主动土压力",

        fx_kn_per_m=(
            -pressure_result.total_resultant_kn_m
        ),

        fy_kn_per_m=0.0,

        application_point=Point2D(
            x_m=wall.base_width_m,
            y_m=pressure_result.total_application_height_m,
        ),
    )

    # --------------------------------------------------
    # 7. 计算土压力对参考点的力矩
    # --------------------------------------------------

    earth_pressure_force_result = calculate_force(
        force=earth_pressure_force,
        reference_point=reference_point,
    )

    # --------------------------------------------------
    # 8. 汇总墙身自重与土压力
    # --------------------------------------------------

    forces = [
        wall_weight.force,
        earth_pressure_force,
    ]

    force_system = calculate_force_system(
        forces=forces,
        reference_point=reference_point,
    )

    # --------------------------------------------------
    # 9. 返回完整结果
    # --------------------------------------------------

    assumptions_note = (
        "本结果采用 Rankine 主动土压力模型。"
        "适用于竖直光滑墙背、水平墙后填土、"
        "无黏性土及无地下水条件。"
        "本版本不考虑地震作用。"
        "墙顶均布附加荷载按 RankineInput 计算。"
    )

    return RankineWallSystemResult(
        geometry=geometry,

        wall_weight=wall_weight,

        earth_pressure=pressure_result,

        earth_pressure_force=earth_pressure_force,

        earth_pressure_force_result=(
            earth_pressure_force_result
        ),

        force_system=force_system,

        assumptions_note=assumptions_note,
    )
