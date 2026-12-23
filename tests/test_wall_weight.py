
import unittest

from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
)

from retaining_wall_ai.engines.statics.forces import Point2D

from retaining_wall_ai.engines.statics.wall_weight import (
    calculate_wall_weight,
)


class TestWallWeight(unittest.TestCase):

    def setUp(self):
        self.wall = GravityWallInput(
            height_m=5.5,
            base_width_m=3.0,
            top_width_m=0.6,
            front_offset_m=0.4,
            unit_weight_kn_m3=23.0,
        )

    def test_geometry_is_calculated_automatically(self):
        result = calculate_wall_weight(self.wall)

        self.assertAlmostEqual(
            result.geometry.area_m2,
            9.9,
        )

        self.assertAlmostEqual(
            result.geometry.weight_kn_per_m,
            227.7,
        )

    def test_weight_force_is_vertical_downward(self):
        result = calculate_wall_weight(self.wall)

        self.assertAlmostEqual(
            result.force.fx_kn_per_m,
            0.0,
        )

        self.assertAlmostEqual(
            result.force.fy_kn_per_m,
            -227.7,
        )

    def test_force_application_point_is_centroid(self):
        result = calculate_wall_weight(self.wall)

        self.assertAlmostEqual(
            result.force.application_point.x_m,
            result.geometry.centroid_x_m,
        )

        self.assertAlmostEqual(
            result.force.application_point.y_m,
            result.geometry.centroid_y_m,
        )

    def test_moment_about_toe(self):
        result = calculate_wall_weight(self.wall)

        expected_moment = (
            -result.geometry.weight_kn_per_m
            * result.geometry.centroid_x_m
        )

        self.assertAlmostEqual(
            result.force_result.moment_kn_m_per_m,
            expected_moment,
        )

    def test_moment_about_custom_reference_point(self):
        reference = Point2D(1.0, 0.0)

        result = calculate_wall_weight(
            self.wall,
            reference_point=reference,
        )

        expected_moment = (
            -(result.geometry.centroid_x_m - 1.0)
            * result.geometry.weight_kn_per_m
        )

        self.assertAlmostEqual(
            result.force_result.moment_kn_m_per_m,
            expected_moment,
        )


if __name__ == "__main__":
    unittest.main()
