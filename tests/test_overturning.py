
"""
挡土墙整体抗倾覆稳定整合测试
"""

import unittest
from math import isclose

from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
)

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
)

from retaining_wall_ai.engines.statics.rankine_force import (
    calculate_rankine_wall_system,
)

from retaining_wall_ai.engines.statics.forces import (
    Point2D,
)

from retaining_wall_ai.engines.stability.overturning import (
    calculate_overturning_stability,
)


class TestOverturning(unittest.TestCase):

    def setUp(self):
        """建立统一的挡土墙计算案例。"""

        self.wall = GravityWallInput(
            height_m=5.5,
            base_width_m=3.0,
            top_width_m=2.6,
            front_offset_m=0.4,
            unit_weight_kn_m3=23.0,
        )

        self.earth_pressure = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            surcharge_kpa=10.0,
        )

        self.wall_system = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.earth_pressure,
            rankine_assumptions_confirmed=True,
            reference_point=Point2D(0.0, 0.0),
        )

    def test_overturning_calculation(self):
        """测试抗倾覆力矩及安全系数计算。"""

        result = calculate_overturning_stability(
            wall_system=self.wall_system,
        )

        # 重力对墙趾的负力矩提供抵抗，土压力正力矩产生倾覆。
        self.assertTrue(
            isclose(
                result.resisting_moment_kn_m_per_m,
                565.8766666667,
                rel_tol=1e-8,
            )
        )

        self.assertTrue(
            isclose(
                result.overturning_moment_kn_m_per_m,
                216.7916666667,
                rel_tol=1e-8,
            )
        )

        self.assertTrue(
            isclose(
                result.overturning_safety_factor,
                565.8766666667 / 216.7916666667,
                rel_tol=1e-8,
            )
        )

        # 验证安全系数计算关系
        self.assertTrue(
            isclose(
                result.overturning_safety_factor,
                result.resisting_moment_kn_m_per_m
                / result.overturning_moment_kn_m_per_m,
                rel_tol=1e-9,
            )
        )

    def test_wrong_wall_system_type(self):
        """错误的整体受力结果类型应当报错。"""

        with self.assertRaises(TypeError):
            calculate_overturning_stability(
                wall_system="invalid",
            )

    def test_assumptions_note_not_required(self):
        """验证当前抗倾覆结果的基本计算字段。"""

        result = calculate_overturning_stability(
            wall_system=self.wall_system,
        )

        self.assertGreater(
            result.resisting_moment_kn_m_per_m,
            0,
        )

        self.assertGreater(
            result.overturning_moment_kn_m_per_m,
            0,
        )


if __name__ == "__main__":
    unittest.main()
