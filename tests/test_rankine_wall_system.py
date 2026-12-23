
import unittest

from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
)

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
)

from retaining_wall_ai.engines.statics.forces import (
    Point2D,
)

from retaining_wall_ai.engines.statics.rankine_force import (
    calculate_rankine_wall_system,
)


class TestRankineWallSystem(unittest.TestCase):

    def setUp(self):

        # 竖直墙背示例
        #
        # base_width = 3.0
        # top_width = 2.6
        # front_offset = 0.4
        #
        # rear_offset = 3.0 - 2.6 - 0.4 = 0
        #
        # 因此墙背为竖直面。

        self.wall = GravityWallInput(
            height_m=5.5,
            base_width_m=3.0,
            top_width_m=2.6,
            front_offset_m=0.4,
            unit_weight_kn_m3=23.0,
        )

        self.pressure = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            surcharge_kpa=10.0,
        )

    def test_rankine_wall_system_calculation(self):

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
        )

        self.assertAlmostEqual(
            result.geometry.rear_offset_m,
            0.0,
        )

        self.assertAlmostEqual(
            result.geometry.area_m2,
            15.4,
        )

    def test_earth_pressure_direction(self):

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
        )

        self.assertLess(
            result.earth_pressure_force.fx_kn_per_m,
            0.0,
        )

        self.assertAlmostEqual(
            result.earth_pressure_force.fy_kn_per_m,
            0.0,
        )

    def test_earth_pressure_application_point(self):

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
        )

        self.assertAlmostEqual(
            result.earth_pressure_force.application_point.x_m,
            self.wall.base_width_m,
        )

        self.assertAlmostEqual(
            result.earth_pressure_force.application_point.y_m,
            result.earth_pressure.total_application_height_m,
        )

    def test_earth_pressure_moment(self):

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
        )

        expected_moment = (
            result.earth_pressure.total_resultant_kn_m
            * result.earth_pressure.total_application_height_m
        )

        self.assertAlmostEqual(
            result.earth_pressure_force_result.moment_kn_m_per_m,
            expected_moment,
        )

    def test_total_horizontal_force(self):

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
        )

        self.assertAlmostEqual(
            result.force_system.total_fx_kn_per_m,
            -result.earth_pressure.total_resultant_kn_m,
        )

    def test_total_vertical_force(self):

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
        )

        self.assertAlmostEqual(
            result.force_system.total_fy_kn_per_m,
            -result.geometry.weight_kn_per_m,
        )

    def test_total_moment(self):

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
        )

        expected_moment = (
            result.wall_weight.force_result.moment_kn_m_per_m
            + result.earth_pressure_force_result.moment_kn_m_per_m
        )

        self.assertAlmostEqual(
            result.force_system.total_moment_kn_m_per_m,
            expected_moment,
        )

    def test_inclined_wall_back_is_rejected(self):

        inclined_wall = GravityWallInput(
            height_m=5.5,
            base_width_m=3.0,
            top_width_m=0.6,
            front_offset_m=0.4,
            unit_weight_kn_m3=23.0,
        )

        with self.assertRaises(ValueError):

            calculate_rankine_wall_system(
                wall=inclined_wall,
                earth_pressure=self.pressure,
                rankine_assumptions_confirmed=True,
            )

    def test_inconsistent_wall_height_is_rejected(self):

        wrong_pressure = RankineInput(
            height_m=6.0,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            surcharge_kpa=10.0,
        )

        with self.assertRaises(ValueError):

            calculate_rankine_wall_system(
                wall=self.wall,
                earth_pressure=wrong_pressure,
                rankine_assumptions_confirmed=True,
            )

    def test_unconfirmed_assumptions_are_rejected(self):

        with self.assertRaises(ValueError):

            calculate_rankine_wall_system(
                wall=self.wall,
                earth_pressure=self.pressure,
                rankine_assumptions_confirmed=False,
            )

    def test_custom_reference_point(self):

        reference = Point2D(0.0, 1.0)

        result = calculate_rankine_wall_system(
            wall=self.wall,
            earth_pressure=self.pressure,
            rankine_assumptions_confirmed=True,
            reference_point=reference,
        )

        self.assertAlmostEqual(
            result.force_system.total_moment_kn_m_per_m,
            (
                result.wall_weight.force_result.moment_kn_m_per_m
                + result.earth_pressure_force_result.moment_kn_m_per_m
            ),
        )


if __name__ == "__main__":
    unittest.main()
