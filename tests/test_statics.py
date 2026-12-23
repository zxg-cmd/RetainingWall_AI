
import unittest

from retaining_wall_ai.engines.statics.forces import (
    Point2D,
    Force2D,
    calculate_force,
    calculate_force_system,
)


class TestStatics(unittest.TestCase):

    def test_vertical_force_moment(self):

        force = Force2D(
            name="墙身自重",
            fx_kn_per_m=0.0,
            fy_kn_per_m=-227.7,
            application_point=Point2D(1.189, 2.139),
        )

        result = calculate_force(
            force,
            Point2D(0.0, 0.0),
        )

        self.assertAlmostEqual(
            result.moment_kn_m_per_m,
            -270.7353,
            places=4,
        )

    def test_horizontal_force_moment(self):

        force = Force2D(
            name="水平土压力",
            fx_kn_per_m=-100.0,
            fy_kn_per_m=0.0,
            application_point=Point2D(1.0, 3.0),
        )

        result = calculate_force(
            force,
            Point2D(0.0, 0.0),
        )

        self.assertAlmostEqual(
            result.moment_kn_m_per_m,
            300.0,
            places=6,
        )

    def test_force_system(self):

        forces = [
            Force2D(
                name="自重",
                fx_kn_per_m=0.0,
                fy_kn_per_m=-100.0,
                application_point=Point2D(2.0, 0.0),
            ),
            Force2D(
                name="水平力",
                fx_kn_per_m=-50.0,
                fy_kn_per_m=0.0,
                application_point=Point2D(0.0, 2.0),
            ),
        ]

        result = calculate_force_system(
            forces,
            Point2D(0.0, 0.0),
        )

        self.assertAlmostEqual(
            result.total_fx_kn_per_m,
            -50.0,
        )

        self.assertAlmostEqual(
            result.total_fy_kn_per_m,
            -100.0,
        )

        self.assertAlmostEqual(
            result.total_moment_kn_m_per_m,
            -100.0,
        )

    def test_empty_force_system(self):

        with self.assertRaises(ValueError):
            calculate_force_system(
                [],
                Point2D(0.0, 0.0),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
