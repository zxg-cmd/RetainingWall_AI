
"""
挡土墙整体受力与抗滑稳定整合测试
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

from retaining_wall_ai.engines.stability.sliding_integration import (
    calculate_integrated_sliding_stability,
)


class TestSlidingIntegration(unittest.TestCase):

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

    def test_integrated_sliding_calculation(self):
        """测试自动读取整体受力并计算抗滑安全系数。"""

        result = calculate_integrated_sliding_stability(
            wall_system=self.wall_system,
            base_friction_angle_deg=25.0,
        )

        self.assertTrue(
            isclose(
                result.normal_force_kn_per_m,
                354.2,
                rel_tol=1e-9,
            )
        )

        self.assertTrue(
            isclose(
                result.horizontal_force_kn_per_m,
                109.0833333333,
                rel_tol=1e-8,
            )
        )

        self.assertTrue(
            result.sliding_result.sliding_safety_factor > 0
        )

    def test_wrong_wall_system_type(self):
        """错误的整体受力结果类型应当报错。"""

        with self.assertRaises(TypeError):
            calculate_integrated_sliding_stability(
                wall_system="invalid",
                base_friction_angle_deg=25.0,
            )

    def test_invalid_base_friction_angle(self):
        """非法基底摩擦角应当报错。"""

        with self.assertRaises(ValueError):
            calculate_integrated_sliding_stability(
                wall_system=self.wall_system,
                base_friction_angle_deg=90.0,
            )

    def test_assumptions_note_exists(self):
        """检查模型适用条件说明。"""

        result = calculate_integrated_sliding_stability(
            wall_system=self.wall_system,
            base_friction_angle_deg=25.0,
        )

        self.assertTrue(result.assumptions_note)


if __name__ == "__main__":
    unittest.main()
