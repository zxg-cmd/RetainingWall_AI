
import unittest

from retaining_wall_ai.engines.earth_pressure.interface import (
    calculate_earth_pressure,
)

from retaining_wall_ai.engines.earth_pressure.rankine import RankineInput

from retaining_wall_ai.engines.coulomb.coulomb import CoulombInput


class TestEarthPressureInterface(unittest.TestCase):

    def test_rankine_interface(self):

        data = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
            surcharge_kpa=0.0,
        )

        result = calculate_earth_pressure("rankine", data)

        self.assertAlmostEqual(
            result.active_coefficient,
            1 / 3,
            places=6,
        )

    def test_coulomb_interface(self):

        data = CoulombInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
        )

        result = calculate_earth_pressure("coulomb", data)

        self.assertAlmostEqual(
            result.active_coefficient,
            1 / 3,
            places=6,
        )

    def test_invalid_model(self):

        data = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
        )

        with self.assertRaises(ValueError):
            calculate_earth_pressure("unknown", data)

    def test_wrong_input_type(self):

        data = RankineInput(
            height_m=5.5,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
        )

        with self.assertRaises(TypeError):
            calculate_earth_pressure("coulomb", data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
