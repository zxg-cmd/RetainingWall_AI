import unittest
import json
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from retaining_wall_ai.design.assessment import (
    BackfillLayerInput,
    BearingInput,
    CantileverGeometryGrid,
    CantileverSchemeInput,
    CombinationRuleInput,
    EconomicInput,
    FoundationLayerInput,
    GravityGeometryGrid,
    GravitySchemeInput,
    ProjectInput,
    compare_wall_schemes,
    generate_cantilever_candidates,
    generate_gravity_candidates,
)
from retaining_wall_ai.design.report import (
    comparison_to_dict,
    render_comparison_json,
    render_comparison_report,
)
from retaining_wall_ai.engines.gravity_wall.geometry import GravityWallInput


def valid_inputs():
    project = ProjectInput(
        project_name="Test project",
        engineering_category="permanent",
        wall_height_m=4.0,
        backfill_slope_deg=0.0,
        backfill_layers=(
            BackfillLayerInput(
                thickness_m=4.0,
                soil_unit_weight_kn_m3=18.0,
                friction_angle_deg=30.0,
            ),
        ),
        groundwater_level_below_grade_m=None,
        surface_load_type="uniform",
        surcharge_kpa=0.0,
        seismic_enabled=False,
        foundation_layers=(
            FoundationLayerInput(
                description="Dense granular soil",
                thickness_m=10.0,
                soil_unit_weight_kn_m3=19.0,
                friction_angle_deg=32.0,
            ),
        ),
        base_friction_angle_deg=30.0,
        wall_type_constraints=("gravity", "cantilever"),
        construction_constraints=(),
        site_constraints=(),
        standard_edition="User supplied, not verified",
    )
    gravity = GravitySchemeInput(
        name="Gravity",
        wall=GravityWallInput(
            height_m=4.0,
            base_width_m=3.2,
            top_width_m=2.8,
            front_offset_m=0.4,
            unit_weight_kn_m3=24.0,
        ),
        foundation_thickness_m=0.5,
        foundation_concrete_unit_weight_kn_m3=24.0,
    )
    cantilever = CantileverSchemeInput(
        name="Cantilever",
        height_m=4.0,
        base_width_m=3.2,
        toe_width_m=0.8,
        stem_thickness_m=0.4,
        foundation_thickness_m=0.5,
        concrete_unit_weight_kn_m3=24.0,
        foundation_concrete_unit_weight_kn_m3=24.0,
    )
    return project, gravity, cantilever


class TestDesignAssessment(unittest.TestCase):
    def test_selects_lowest_concrete_volume_with_contact_evidence(self):
        project, gravity, cantilever = valid_inputs()

        result = compare_wall_schemes(project, gravity, cantilever)

        self.assertEqual(result.recommended_scheme, "Cantilever")
        self.assertEqual(result.economic_ranking, ("Cantilever", "Gravity"))
        self.assertTrue(
            all(item.eligible_for_material_proxy_ranking
                for item in result.candidates)
        )
        self.assertLess(
            result.candidates[1].concrete_volume_m3_per_m,
            result.candidates[0].concrete_volume_m3_per_m,
        )
        self.assertTrue(
            all(item.code_check_status == "not_assessed"
                for item in result.candidates)
        )

    def test_report_discloses_unverified_rules_and_limited_economics(self):
        project, gravity, cantilever = valid_inputs()
        report = render_comparison_report(
            compare_wall_schemes(project, gravity, cantilever)
        )

        self.assertIn("formal mode is blocked", report)
        self.assertIn("bearing capacity", report)
        self.assertIn("not a code-approved design", report)
        self.assertIn("Sliding FS*", report)

    def test_multiple_layers_are_rejected_not_averaged(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{
                **project.__dict__,
                "backfill_layers": project.backfill_layers * 2,
            }
        )

        with self.assertRaisesRegex(ValueError, "Only one homogeneous"):
            compare_wall_schemes(project, gravity, cantilever)

    def test_groundwater_is_rejected(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{**project.__dict__, "groundwater_level_below_grade_m": 2.0}
        )

        with self.assertRaisesRegex(ValueError, "Groundwater is not supported"):
            compare_wall_schemes(project, gravity, cantilever)

    def test_seismic_action_is_rejected(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{**project.__dict__, "seismic_enabled": True}
        )

        with self.assertRaisesRegex(ValueError, "Seismic loading"):
            compare_wall_schemes(project, gravity, cantilever)

    def test_slope_and_cohesion_are_not_silently_ignored(self):
        project, gravity, cantilever = valid_inputs()
        with self.assertRaisesRegex(ValueError, "horizontal backfill"):
            compare_wall_schemes(
                ProjectInput(**{**project.__dict__, "backfill_slope_deg": 5.0}),
                gravity,
                cantilever,
            )
        cohesive = BackfillLayerInput(4.0, 18.0, 30.0, cohesion_kpa=10.0)
        with self.assertRaisesRegex(ValueError, "Cohesive-soil pressure"):
            compare_wall_schemes(
                ProjectInput(
                    **{**project.__dict__, "backfill_layers": (cohesive,)}
                ),
                gravity,
                cantilever,
            )

    def test_partial_backfill_layer_is_rejected(self):
        project, gravity, cantilever = valid_inputs()
        shallow_layer = BackfillLayerInput(
            thickness_m=3.0,
            soil_unit_weight_kn_m3=18.0,
            friction_angle_deg=30.0,
        )

        with self.assertRaisesRegex(ValueError, "does not cover"):
            compare_wall_schemes(
                ProjectInput(
                    **{**project.__dict__, "backfill_layers": (shallow_layer,)}
                ),
                gravity,
                cantilever,
            )

    def test_non_uniform_surface_load_is_rejected(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{**project.__dict__, "surface_load_type": "line"}
        )

        with self.assertRaisesRegex(ValueError, "Only a uniform surcharge"):
            compare_wall_schemes(project, gravity, cantilever)

    def test_formal_mode_is_blocked_without_verified_combinations(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{**project.__dict__, "analysis_mode": "formal"}
        )

        with self.assertRaisesRegex(ValueError, "Formal design is blocked"):
            compare_wall_schemes(project, gravity, cantilever)

    def test_user_entered_combination_rules_remain_unverified_and_unapplied(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{
                **project.__dict__,
                "combination_rules": (
                    CombinationRuleInput(
                        name="ULS gravity",
                        code_reference="User named standard edition",
                        clause_reference="Clause X",
                        applicable_conditions="Permanent wall",
                        factors=(1.2, 1.5),
                    ),
                ),
            }
        )

        result = compare_wall_schemes(project, gravity, cantilever)
        report = render_comparison_report(result)

        self.assertIn("unverified combination rule", report)
        self.assertIn("Clause X", report)
        self.assertEqual(result.candidates[0].code_check_status, "not_assessed")
        self.assertIn("not_applied", result.combination_status)

    def test_user_cannot_mark_unreviewed_combination_verified(self):
        project, gravity, cantilever = valid_inputs()
        rule = CombinationRuleInput(
            name="Rule",
            code_reference="Standard",
            clause_reference="4.1",
            applicable_conditions="Permanent",
            factors=(1.0,),
            verification_status="verified",
        )
        project = ProjectInput(
            **{**project.__dict__, "combination_rules": (rule,)}
        )

        with self.assertRaisesRegex(ValueError, "cannot mark combination rules verified"):
            compare_wall_schemes(project, gravity, cantilever)

    def test_unmodelled_site_constraints_block_scheme_recommendation(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{**project.__dict__, "site_constraints": ("adjacent utility",)}
        )

        with self.assertRaisesRegex(ValueError, "site_constraints are not evaluated"):
            compare_wall_schemes(project, gravity, cantilever)

    def test_height_mismatch_is_rejected(self):
        project, gravity, cantilever = valid_inputs()
        wrong_height = CantileverSchemeInput(
            **{**cantilever.__dict__, "height_m": 3.0}
        )

        with self.assertRaisesRegex(ValueError, "height must match"):
            compare_wall_schemes(project, gravity, wrong_height)

    def test_nonviable_candidates_do_not_receive_recommendation(self):
        project, gravity, cantilever = valid_inputs()
        weak_gravity = GravitySchemeInput(
            name=gravity.name,
            wall=GravityWallInput(
                height_m=4.0,
                base_width_m=1.0,
                top_width_m=0.6,
                front_offset_m=0.4,
                unit_weight_kn_m3=10.0,
            ),
            foundation_thickness_m=0.1,
            foundation_concrete_unit_weight_kn_m3=24.0,
        )
        weak_cantilever = CantileverSchemeInput(
            **{
                **cantilever.__dict__,
                "base_width_m": 1.0,
                "toe_width_m": 0.2,
                "stem_thickness_m": 0.4,
                "foundation_thickness_m": 0.1,
            }
        )
        result = compare_wall_schemes(
            project,
            weak_gravity,
            weak_cantilever,
        )

        self.assertIsNone(result.recommended_scheme)
        self.assertEqual(result.economic_ranking, ())
        self.assertFalse(
            result.candidates[0].eligible_for_material_proxy_ranking
        )

    def test_geometry_grids_are_generated_and_screened(self):
        project, _, _ = valid_inputs()
        gravity_candidates = generate_gravity_candidates(
            project,
            GravityGeometryGrid(
                base_widths_m=(3.0, 3.5),
                top_widths_m=(2.6, 3.1),
                front_offsets_m=(0.4,),
                foundation_thicknesses_m=(0.5,),
                wall_unit_weight_kn_m3=24.0,
                foundation_concrete_unit_weight_kn_m3=24.0,
            ),
        )
        cantilever_candidates = generate_cantilever_candidates(
            project,
            CantileverGeometryGrid(
                base_widths_m=(3.2,),
                toe_widths_m=(0.8,),
                stem_thicknesses_m=(0.4,),
                foundation_thicknesses_m=(0.5,),
                concrete_unit_weight_kn_m3=24.0,
                foundation_concrete_unit_weight_kn_m3=24.0,
            ),
        )

        result = compare_wall_schemes(
            project, gravity_candidates, cantilever_candidates
        )

        self.assertEqual(len(gravity_candidates), 2)
        self.assertEqual(result.geometry_candidates_generated, 3)
        self.assertTrue(result.recommended_scheme)

    def test_user_supplied_bearing_pressure_filters_candidate(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{
                **project.__dict__,
                "bearing_input": BearingInput(
                    allowable_gross_pressure_kpa=100.0,
                    source_reference="Geotechnical report G-01, page 12",
                ),
            }
        )

        result = compare_wall_schemes(project, gravity, cantilever)

        self.assertFalse(result.candidates[0].bearing_check_passed)
        self.assertEqual(
            result.candidates[0].bearing_source_reference,
            "Geotechnical report G-01, page 12",
        )
        self.assertNotIn("Gravity", result.economic_ranking)
        self.assertTrue(result.candidates[1].bearing_check_passed)

    def test_user_cost_and_candidate_maintenance_drive_cost_ranking(self):
        project, gravity, cantilever = valid_inputs()
        project = ProjectInput(
            **{
                **project.__dict__,
                "economics": EconomicInput(
                    currency="USD",
                    concrete_cost_per_m3=100.0,
                    excavation_cost_per_m3=10.0,
                ),
            }
        )
        gravity = GravitySchemeInput(
            **{**gravity.__dict__, "maintenance_present_value_per_m": 0.0}
        )
        cantilever = CantileverSchemeInput(
            **{**cantilever.__dict__, "maintenance_present_value_per_m": 2000.0}
        )

        result = compare_wall_schemes(project, gravity, cantilever)

        self.assertEqual(result.cost_ranking, ("Gravity", "Cantilever"))
        self.assertEqual(result.recommended_scheme, "Gravity")

    def test_cantilever_internal_action_demands(self):
        project, gravity, cantilever = valid_inputs()
        result = compare_wall_schemes(project, gravity, cantilever)
        candidate = next(
            item for item in result.candidates if item.scheme == "cantilever"
        )

        self.assertAlmostEqual(candidate.stem_base_shear_kn_per_m, 48.0)
        self.assertAlmostEqual(candidate.stem_base_moment_kn_m_per_m, 64.0)
        self.assertIsNotNone(candidate.toe_root_moment_kn_m_per_m)
        self.assertIsNotNone(candidate.heel_root_moment_kn_m_per_m)

    def test_json_report_round_trips_and_keeps_unverified_status(self):
        project, gravity, cantilever = valid_inputs()
        comparison = compare_wall_schemes(project, gravity, cantilever)

        parsed = json.loads(render_comparison_json(comparison))

        self.assertEqual(parsed["standard_edition"], project.standard_edition)
        self.assertEqual(
            parsed["combination_status"],
            "not_applied: no verified and implemented code combination rules or clauses are available; formal mode is blocked",
        )
        self.assertEqual(parsed["geometry_candidates_generated"], 2)
        self.assertEqual(
            comparison_to_dict(comparison)["candidates"][0]["code_check_status"],
            "not_assessed",
        )

    def test_cli_example_input_is_loadable(self):
        from retaining_wall_ai.design.cli import _read_inputs

        example = (
            Path(__file__).resolve().parents[1]
            / "examples"
            / "screening_case.json"
        )

        project, gravity, cantilever = _read_inputs(example)
        result = compare_wall_schemes(project, gravity, cantilever)

        self.assertEqual(project.wall_type_constraints, ("gravity", "cantilever"))
        self.assertEqual(len(result.candidates), 2)

    def test_cli_parses_geometry_grid_and_cost_inputs(self):
        from retaining_wall_ai.design.cli import _read_inputs

        example = (
            Path(__file__).resolve().parents[1]
            / "examples"
            / "screening_case.json"
        )
        payload = json.loads(example.read_text(encoding="utf-8"))
        payload["gravity"] = {
            "grid": {
                "base_widths_m": [3.2, 3.4],
                "top_widths_m": [2.8, 3.0],
                "front_offsets_m": [0.4],
                "foundation_thicknesses_m": [0.5],
                "wall_unit_weight_kn_m3": 24.0,
                "foundation_concrete_unit_weight_kn_m3": 24.0,
            }
        }
        payload["project"]["economics"] = {
            "currency": "USD",
            "concrete_cost_per_m3": 150.0,
            "excavation_cost_per_m3": 25.0,
        }

        with TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "grid.json"
            input_path.write_text(
                json.dumps(payload),
                encoding="utf-8",
            )
            project, gravity, cantilever = _read_inputs(input_path)
            comparison = compare_wall_schemes(
                project, gravity, cantilever
            )

        self.assertEqual(len(gravity), 2)
        self.assertEqual(comparison.geometry_candidates_generated, 3)
        self.assertEqual(comparison.currency, "USD")
        self.assertTrue(comparison.cost_ranking)


if __name__ == "__main__":
    unittest.main()
