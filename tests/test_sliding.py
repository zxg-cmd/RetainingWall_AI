
"""
挡土墙抗滑稳定验算模块单元测试
"""

import unittest
from math import inf, isclose, nan

from retaining_wall_ai.engines.stability.sliding import (
    SlidingInput,
    calculate_sliding_stability,
)


class TestSlidingStability(unittest.TestCase):

    def test_basic_sliding_calculation(self):
        """测试正常抗滑计算。"""

        data = SlidingInput(
            normal_force_kn_per_m=300,
            horizontal_force_kn_per_m=100,
            base_friction_angle_deg=30,
        )

        result = calculate_sliding_stability(data)

        self.assertTrue(
            isclose(
                result.friction_resistance_kn_per_m,
                173.2050807569,
                rel_tol=1e-9,
            )
        )

        self.assertTrue(
            isclose(
                result.sliding_safety_factor,
                1.7320508076,
                rel_tol=1e-9,
            )
        )

    def test_zero_horizontal_force(self):
        """水平滑动力为零时，安全系数为正无穷。"""

        data = SlidingInput(
            normal_force_kn_per_m=300,
            horizontal_force_kn_per_m=0,
            base_friction_angle_deg=30,
        )

        result = calculate_sliding_stability(data)

        self.assertEqual(
            result.sliding_safety_factor,
            inf,
        )

    def test_zero_friction_angle(self):
        """基底摩擦角为零时，摩擦阻力为零。"""

        data = SlidingInput(
            normal_force_kn_per_m=300,
            horizontal_force_kn_per_m=100,
            base_friction_angle_deg=0,
        )

        result = calculate_sliding_stability(data)

        self.assertAlmostEqual(
            result.friction_resistance_kn_per_m,
            0.0,
        )

        self.assertAlmostEqual(
            result.sliding_safety_factor,
            0.0,
        )

    def test_zero_normal_force(self):
        """法向力为零时，基底摩擦阻力为零。"""

        data = SlidingInput(
            normal_force_kn_per_m=0,
            horizontal_force_kn_per_m=100,
            base_friction_angle_deg=30,
        )

        result = calculate_sliding_stability(data)

        self.assertAlmostEqual(
            result.friction_resistance_kn_per_m,
            0.0,
        )

    def test_negative_normal_force(self):
        """法向力不能为负数。"""

        data = SlidingInput(-100, 100, 30)

        with self.assertRaises(ValueError):
            calculate_sliding_stability(data)

    def test_negative_horizontal_force(self):
        """水平滑动力不能为负数。"""

        data = SlidingInput(300, -100, 30)

        with self.assertRaises(ValueError):
            calculate_sliding_stability(data)

    def test_invalid_friction_angle(self):
        """非法基底摩擦角应当报错。"""

        for angle in (-1, 90, 100):
            with self.subTest(angle=angle):
                data = SlidingInput(300, 100, angle)

                with self.assertRaises(ValueError):
                    calculate_sliding_stability(data)

    def test_nan_input(self):
        """NaN 输入应当报错。"""

        data = SlidingInput(300, 100, nan)

        with self.assertRaises(ValueError):
            calculate_sliding_stability(data)

    def test_infinite_input(self):
        """无穷大输入应当报错。"""

        data = SlidingInput(inf, 100, 30)

        with self.assertRaises(ValueError):
            calculate_sliding_stability(data)


if __name__ == "__main__":
    unittest.main()
