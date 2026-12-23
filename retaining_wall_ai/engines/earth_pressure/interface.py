
"""
统一土压力计算接口 V1.0

负责：
1. 统一土压力模型调用入口
2. 根据模型名称选择计算引擎
3. 避免上层设计程序直接依赖具体公式
"""

from typing import Literal

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
    calculate_rankine_active_pressure,
)

from retaining_wall_ai.engines.coulomb.coulomb import (
    CoulombInput,
    calculate_coulomb_active_pressure,
)


PressureModel = Literal["rankine", "coulomb"]


def calculate_earth_pressure(
    model: PressureModel,
    data: RankineInput | CoulombInput,
):
    """统一调用土压力计算引擎"""

    if model == "rankine":

        if not isinstance(data, RankineInput):
            raise TypeError("朗肯模型必须使用 RankineInput。")

        return calculate_rankine_active_pressure(data)

    elif model == "coulomb":

        if not isinstance(data, CoulombInput):
            raise TypeError("库仑模型必须使用 CoulombInput。")

        return calculate_coulomb_active_pressure(data)

    else:
        raise ValueError(
            f"暂不支持土压力模型：{model}"
        )
