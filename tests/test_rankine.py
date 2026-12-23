
"""
朗肯主动土压力模块自动化测试

使用Python自带unittest，不需要额外安装pytest。
"""

import unittest

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
    calculate_rankine_active_pressure,
)


class TestRankinePressure(unittest.TestCase):

    def setUp(self):
        """建立标准测试工况"""

        self.data = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            surcharge_kpa=10.0,
        )

        self.result = calculate_rankine_active_pressure(self.data)

    def test_active_coefficient(self):
        """测试主动土压力系数"""

        self.assertAlmostEqual(
            self.result.active_coefficient,
            1.0 / 3.0,
            places=6,
        )

    def test_soil_pressure(self):
        """测试自重土压力"""

        self.assertAlmostEqual(
            self.result.soil_pressure_bottom_kpa,
            33.0,
            places=6,
        )

    def test_surcharge_pressure(self):
        """测试附加荷载土压力"""

        self.assertAlmostEqual(
            self.result.surcharge_pressure_kpa,
            10.0 / 3.0,
            places=6,
        )

    def test_total_resultant(self):
        """测试总土压力合力"""

        self.assertAlmostEqual(
            self.result.total_resultant_kn_m,
            109.0833333333,
            places=6,
        )

    def test_total_moment(self):
        """测试对墙底的总力矩"""

        self.assertAlmostEqual(
            self.result.total_moment_kn_m_per_m,
            216.7916666667,
            places=6,
        )

    def test_application_height(self):
        """测试总合力作用点"""

        self.assertAlmostEqual(
            self.result.total_application_height_m,
            216.7916666667 / 109.0833333333,
            places=6,
        )

    def test_zero_surcharge(self):
        """测试没有附加荷载的情况"""

        data = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            surcharge_kpa=0.0,
        )

        result = calculate_rankine_active_pressure(data)

        self.assertAlmostEqual(
            result.surcharge_resultant_kn_m,
            0.0,
            places=6,
        )

        self.assertAlmostEqual(
            result.total_resultant_kn_m,
            90.75,
            places=6,
        )

    def test_invalid_height(self):
        """测试非法墙高"""

        data = RankineInput(
            height_m=-5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
        )

        with self.assertRaises(ValueError):
            calculate_rankine_active_pressure(data)

    def test_invalid_friction_angle(self):
        """测试非法内摩擦角"""

        data = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=90.0,
        )

        with self.assertRaises(ValueError):
            calculate_rankine_active_pressure(data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
