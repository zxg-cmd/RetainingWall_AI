
"""
挡土墙抗倾覆稳定验算模块 V1.0

约定：
逆时针力矩为正，顺时针力矩为负。
以墙趾作为力矩参考点。
"""

from dataclasses import dataclass
from math import inf, isfinite

from retaining_wall_ai.engines.statics.forces import (
    Force2D,
    Point2D,
    calculate_force,
)
from retaining_wall_ai.engines.statics.rankine_force import (
    RankineWallSystemResult,
)


@dataclass(frozen=True)
class OverturningResult:
    """抗倾覆稳定验算结果"""

    resisting_moment_kn_m_per_m: float
    overturning_moment_kn_m_per_m: float
    overturning_safety_factor: float


def calculate_overturning_stability(
    wall_system: RankineWallSystemResult,
) -> OverturningResult:
    """根据整体受力结果计算墙趾抗倾覆安全系数。

    With the repository's axes, gravity loads have negative moments and
    active pressure on the retained face has positive moments. Resisting and
    overturning moments are therefore classified by those physical signs.
    """

    if not isinstance(wall_system, RankineWallSystemResult):
        raise TypeError(
            "wall_system 必须为 RankineWallSystemResult 类型。"
        )

    return calculate_overturning_stability_from_forces(
        [
            wall_system.wall_weight.force,
            wall_system.earth_pressure_force,
        ]
    )


def calculate_overturning_stability_from_forces(
    forces: list[Force2D],
) -> OverturningResult:
    """Compute resistance/overturning for a force set about the wall toe."""

    if not forces:
        raise ValueError("力的集合不能为空。")

    moments = [
        calculate_force(force, Point2D(0.0, 0.0)).moment_kn_m_per_m
        for force in forces
    ]
    if not all(isfinite(moment) for moment in moments):
        raise ValueError("输入力矩必须为有限数值。")

    resisting_moment = sum(max(-moment, 0.0) for moment in moments)
    overturning_moment = sum(max(moment, 0.0) for moment in moments)

    if overturning_moment == 0:
        safety_factor = inf
    else:
        safety_factor = (
            resisting_moment / overturning_moment
        )

    return OverturningResult(
        resisting_moment_kn_m_per_m=resisting_moment,
        overturning_moment_kn_m_per_m=overturning_moment,
        overturning_safety_factor=safety_factor,
    )
