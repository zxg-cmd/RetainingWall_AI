
"""
挡土墙整体受力系统与抗滑稳定验算整合模块 V1.0

功能：
1. 从 RankineWallSystemResult 自动读取整体水平力和竖向力；
2. 自动计算基底法向力；
3. 自动计算水平滑动力；
4. 调用抗滑稳定计算模块；
5. 返回整体抗滑验算结果。

当前适用范围：
仅适用于当前已建立的墙体自重 + Rankine 主动土压力模型。
不考虑基底黏着力和墙前被动土压力。
"""

from dataclasses import dataclass

from retaining_wall_ai.engines.statics.rankine_force import (
    RankineWallSystemResult,
)

from retaining_wall_ai.engines.stability.sliding import (
    SlidingInput,
    SlidingResult,
    calculate_sliding_stability,
)


@dataclass(frozen=True)
class SlidingIntegrationResult:
    """整体受力系统与抗滑验算整合结果。"""

    normal_force_kn_per_m: float
    horizontal_force_kn_per_m: float
    base_friction_angle_deg: float
    sliding_result: SlidingResult
    assumptions_note: str


def calculate_integrated_sliding_stability(
    wall_system: RankineWallSystemResult,
    base_friction_angle_deg: float,
) -> SlidingIntegrationResult:
    """
    根据挡土墙整体受力结果自动计算抗滑稳定。

    坐标约定：
        X 向右为正；
        Y 向上为正。

    当前模型中：
        水平滑动力 H = abs(total_fx)
        基底法向力 N = -total_fy

    注意：
        仅当竖向合力向下且基底保持受压时，
        才能采用上述法向力计算方式。
    """

    if not isinstance(wall_system, RankineWallSystemResult):
        raise TypeError(
            "wall_system 必须为 RankineWallSystemResult 类型。"
        )

    total_fx = wall_system.force_system.total_fx_kn_per_m
    total_fy = wall_system.force_system.total_fy_kn_per_m

    # 当前简化模型不接受竖向合力向上或为零的情况
    if total_fy >= 0:
        raise ValueError(
            "当前模型要求整体竖向合力向下，"
            "且基底法向力必须大于零。"
        )

    # 自动提取水平滑动力和基底法向力
    horizontal_force = abs(total_fx)
    normal_force = -total_fy

    # 调用已经验证过的抗滑计算模块
    sliding_result = calculate_sliding_stability(
        SlidingInput(
            normal_force_kn_per_m=normal_force,
            horizontal_force_kn_per_m=horizontal_force,
            base_friction_angle_deg=base_friction_angle_deg,
        )
    )

    assumptions_note = (
        "抗滑验算采用基底摩擦阻力模型；"
        "法向力由当前 Rankine 整体受力系统的竖向合力计算；"
        "水平滑动力由整体水平合力的绝对值计算；"
        "不考虑基底黏着力及墙前被动土压力；"
        "本结果尚未考虑基底偏心、接触压力分布及地基承载力验算。"
    )

    return SlidingIntegrationResult(
        normal_force_kn_per_m=normal_force,
        horizontal_force_kn_per_m=horizontal_force,
        base_friction_angle_deg=base_friction_angle_deg,
        sliding_result=sliding_result,
        assumptions_note=assumptions_note,
    )
