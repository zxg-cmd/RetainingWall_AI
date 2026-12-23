
import unittest

from retaining_wall_ai.engines.coulomb.coulomb import (
    CoulombInput,
    calculate_coulomb_active_pressure,
)


class TestCoulombPressure(unittest.TestCase):

    def test_coulomb_matches_rankine(self):
        """竖直光滑墙背、水平填土时与朗肯系数一致"""

        data = CoulombInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            wall_friction_angle_deg=0.0,
            wall_back_angle_deg=90.0,
            backfill_slope_deg=0.0,
        )

        result = calculate_coulomb_active_pressure(data)

        self.assertAlmostEqual(
            result.active_coefficient,
            1.0 / 3.0,
            places=6,
        )

        self.assertAlmostEqual(
            result.resultant_kn_m,
            90.75,
            places=6,
        )

    def test_wall_friction_changes_coefficient(self):
        """墙土摩擦角变化应影响库仑土压力系数"""

        smooth = CoulombInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            wall_friction_angle_deg=0.0,
        )

        friction = CoulombInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            wall_friction_angle_deg=15.0,
        )

        result_smooth = calculate_coulomb_active_pressure(smooth)
        result_friction = calculate_coulomb_active_pressure(friction)

        self.assertNotAlmostEqual(
            result_smooth.active_coefficient,
            result_friction.active_coefficient,
            places=6,
        )

    def test_invalid_height(self):
        """非法墙高应当报错"""

        data = CoulombInput(
            height_m=-5.0,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
        )

        with self.assertRaises(ValueError):
            calculate_coulomb_active_pressure(data)

    def test_invalid_friction_angle(self):
        """非法土体内摩擦角应当报错"""

        data = CoulombInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=90.0,
        )

        with self.assertRaises(ValueError):
            calculate_coulomb_active_pressure(data)

    def test_invalid_wall_friction(self):
        """墙土摩擦角不能大于等于土体内摩擦角"""

        data = CoulombInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            wall_friction_angle_deg=30.0,
        )

        with self.assertRaises(ValueError):
            calculate_coulomb_active_pressure(data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
