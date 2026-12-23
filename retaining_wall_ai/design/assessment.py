"""Conservative project validation and retaining-wall scheme screening.

This module deliberately does not apply code load combinations or acceptance
limits. Its results are preliminary mechanics and quantity comparisons only.
"""

from dataclasses import dataclass
from itertools import product
from math import isfinite
from typing import Iterable, Literal

from retaining_wall_ai.engines.earth_pressure.rankine import (
    RankineInput,
    RankineResult,
    calculate_rankine_active_pressure,
)
from retaining_wall_ai.engines.gravity_wall.geometry import (
    GravityWallInput,
    calculate_gravity_wall_geometry,
)
from retaining_wall_ai.engines.stability.overturning import (
    OverturningResult,
    calculate_overturning_stability_from_forces,
)
from retaining_wall_ai.engines.stability.sliding import (
    SlidingInput,
    SlidingResult,
    calculate_sliding_stability,
)
from retaining_wall_ai.engines.statics.forces import (
    Force2D,
    ForceSystemResult,
    Point2D,
    calculate_force_system,
)


@dataclass(frozen=True)
class BackfillLayerInput:
    """Homogeneous layer properties used by the currently supported model."""

    thickness_m: float
    soil_unit_weight_kn_m3: float
    friction_angle_deg: float
    cohesion_kpa: float = 0.0


@dataclass(frozen=True)
class FoundationLayerInput:
    """Descriptive foundation profile; no bearing resistance is inferred."""

    description: str
    thickness_m: float
    soil_unit_weight_kn_m3: float
    friction_angle_deg: float
    cohesion_kpa: float = 0.0


@dataclass(frozen=True)
class BearingInput:
    """Explicitly sourced gross allowable service pressure from the user."""

    allowable_gross_pressure_kpa: float
    source_reference: str


@dataclass(frozen=True)
class EconomicInput:
    currency: str
    concrete_cost_per_m3: float
    excavation_cost_per_m3: float


@dataclass(frozen=True)
class CombinationRuleInput:
    """User-recorded combination citation; never executed by this release."""

    name: str
    code_reference: str
    clause_reference: str
    applicable_conditions: str
    factors: tuple[float, ...]
    verification_status: Literal["unverified"] = "unverified"


@dataclass(frozen=True)
class ProjectInput:
    """Explicit engineering inputs for a preliminary project assessment.

    ``None`` for groundwater means the user has confirmed that groundwater is
    absent from the modelled wall/backfill zone. Empty constraint tuples mean
    no constraints were reported.
    """

    project_name: str
    engineering_category: str
    wall_height_m: float
    backfill_slope_deg: float
    backfill_layers: tuple[BackfillLayerInput, ...]
    groundwater_level_below_grade_m: float | None
    surface_load_type: str
    surcharge_kpa: float
    seismic_enabled: bool
    foundation_layers: tuple[FoundationLayerInput, ...]
    base_friction_angle_deg: float
    wall_type_constraints: tuple[str, ...]
    construction_constraints: tuple[str, ...]
    site_constraints: tuple[str, ...]
    standard_edition: str
    analysis_mode: Literal["screening", "formal"] = "screening"
    bearing_input: BearingInput | None = None
    economics: EconomicInput | None = None
    code_references: tuple[str, ...] = ()
    combination_rules: tuple[CombinationRuleInput, ...] = ()


@dataclass(frozen=True)
class GravitySchemeInput:
    name: str
    wall: GravityWallInput
    foundation_thickness_m: float
    foundation_concrete_unit_weight_kn_m3: float
    construction_duration_days: float | None = None
    construction_complexity_score: float | None = None
    maintenance_present_value_per_m: float | None = None


@dataclass(frozen=True)
class CantileverSchemeInput:
    name: str
    height_m: float
    base_width_m: float
    toe_width_m: float
    stem_thickness_m: float
    foundation_thickness_m: float
    concrete_unit_weight_kn_m3: float
    foundation_concrete_unit_weight_kn_m3: float
    construction_duration_days: float | None = None
    construction_complexity_score: float | None = None
    maintenance_present_value_per_m: float | None = None


@dataclass(frozen=True)
class GravityGeometryGrid:
    base_widths_m: tuple[float, ...]
    top_widths_m: tuple[float, ...]
    front_offsets_m: tuple[float, ...]
    foundation_thicknesses_m: tuple[float, ...]
    wall_unit_weight_kn_m3: float
    foundation_concrete_unit_weight_kn_m3: float


@dataclass(frozen=True)
class CantileverGeometryGrid:
    base_widths_m: tuple[float, ...]
    toe_widths_m: tuple[float, ...]
    stem_thicknesses_m: tuple[float, ...]
    foundation_thicknesses_m: tuple[float, ...]
    concrete_unit_weight_kn_m3: float
    foundation_concrete_unit_weight_kn_m3: float


@dataclass(frozen=True)
class CandidateAssessment:
    """Calculated quantities and mechanics for one candidate section."""

    name: str
    scheme: str
    concrete_volume_m3_per_m: float
    foundation_concrete_volume_m3_per_m: float
    foundation_plan_area_m2_per_m: float
    footprint_width_m: float
    excavation_volume_proxy_m3_per_m: float
    active_pressure_coefficient: float
    earth_pressure_resultant_kn_per_m: float
    normal_force_kn_per_m: float
    sliding: SlidingResult | None
    overturning: OverturningResult
    resultant_x_from_toe_m: float | None
    eccentricity_toward_toe_m: float | None
    bearing_pressure_toe_kpa: float | None
    bearing_pressure_heel_kpa: float | None
    bearing_allowable_gross_pressure_kpa: float | None
    bearing_source_reference: str | None
    bearing_check_passed: bool | None
    direct_cost_proxy: float | None
    total_cost_proxy: float | None
    construction_duration_days: float | None
    construction_complexity_score: float | None
    maintenance_present_value_per_m: float | None
    stem_base_shear_kn_per_m: float | None
    stem_base_moment_kn_m_per_m: float | None
    toe_root_shear_kn_per_m: float | None
    toe_root_moment_kn_m_per_m: float | None
    heel_root_shear_kn_per_m: float | None
    heel_root_moment_kn_m_per_m: float | None
    force_system: ForceSystemResult
    full_compression_contact: bool | None
    eligible_for_material_proxy_ranking: bool
    screening_issues: tuple[str, ...]
    code_check_status: str
    supporting_parameters: tuple[str, ...]
    analysis_basis: str


@dataclass(frozen=True)
class SchemeComparison:
    project_name: str
    standard_edition: str
    currency: str | None
    applicability: str
    supporting_parameters: tuple[str, ...]
    combination_status: str
    unassessed_checks: tuple[str, ...]
    candidates: tuple[CandidateAssessment, ...]
    geometry_candidates_generated: int
    economic_ranking: tuple[str, ...]
    ranking_basis: str
    cost_ranking_basis: str
    cost_ranking: tuple[str, ...]
    recommended_scheme: str | None
    alternative_schemes: tuple[str, ...]
    recommendation_note: str


def _require_finite(name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be a finite number.")


def validate_project_input(project: ProjectInput) -> None:
    """Reject missing, contradictory, or unsupported project assumptions."""

    if not isinstance(project, ProjectInput):
        raise TypeError("project must be a ProjectInput.")

    for field_name in (
        "project_name",
        "engineering_category",
        "standard_edition",
    ):
        value = getattr(project, field_name)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} is required.")

    if project.analysis_mode == "formal":
        raise ValueError(
            "Formal design is blocked: verified code load combinations, "
            "clause applicability, and acceptance criteria are not available."
        )
    if project.analysis_mode != "screening":
        raise ValueError("analysis_mode must be 'screening' or 'formal'.")

    _require_finite("wall_height_m", project.wall_height_m)
    _require_finite("backfill_slope_deg", project.backfill_slope_deg)
    _require_finite("surcharge_kpa", project.surcharge_kpa)
    _require_finite("base_friction_angle_deg", project.base_friction_angle_deg)

    if project.wall_height_m <= 0:
        raise ValueError("wall_height_m must be greater than zero.")
    if abs(project.backfill_slope_deg) > 1e-9:
        raise ValueError(
            "The supported Rankine integration requires horizontal backfill; "
            "a non-zero backfill_slope_deg is unsupported."
        )
    if project.surcharge_kpa < 0:
        raise ValueError("surcharge_kpa cannot be negative.")
    if project.surface_load_type != "uniform":
        raise ValueError(
            "Only a uniform surcharge is supported; other surface-load "
            "distributions must not be approximated as uniform."
        )
    if type(project.seismic_enabled) is not bool:
        raise ValueError("seismic_enabled must be explicitly true or false.")
    if project.seismic_enabled:
        raise ValueError(
            "Seismic loading is outside the current model applicability."
        )
    if project.groundwater_level_below_grade_m is not None:
        _require_finite(
            "groundwater_level_below_grade_m",
            project.groundwater_level_below_grade_m,
        )
        if project.groundwater_level_below_grade_m < 0:
            raise ValueError("Groundwater depth cannot be negative.")
        raise ValueError(
            "Groundwater is not supported by the current pressure and "
            "stability models; water pressures must not be omitted."
        )
    if not 0 <= project.base_friction_angle_deg < 90:
        raise ValueError(
            "base_friction_angle_deg must be between 0 and 90 degrees."
        )
    if not isinstance(project.wall_type_constraints, tuple) or not project.wall_type_constraints:
        raise ValueError(
            "wall_type_constraints must explicitly list allowed wall types."
        )
    supported_wall_types = {"gravity", "cantilever"}
    if any(
        not isinstance(wall_type, str) or wall_type not in supported_wall_types
        for wall_type in project.wall_type_constraints
    ):
        raise ValueError(
            "Only 'gravity' and 'cantilever' wall type constraints are "
            "currently implemented."
        )
    if len(set(project.wall_type_constraints)) != len(
        project.wall_type_constraints
    ):
        raise ValueError("wall_type_constraints must not contain duplicates.")
    if not isinstance(project.code_references, tuple) or any(
        not isinstance(reference, str) or not reference.strip()
        for reference in project.code_references
    ):
        raise ValueError("code_references must be a tuple of non-empty strings.")
    if not isinstance(project.combination_rules, tuple):
        raise ValueError("combination_rules must be a tuple.")
    for index, rule in enumerate(project.combination_rules):
        if not isinstance(rule, CombinationRuleInput):
            raise TypeError(
                "Each combination rule must be a CombinationRuleInput."
            )
        for field_name in (
            "name",
            "code_reference",
            "clause_reference",
            "applicable_conditions",
        ):
            value = getattr(rule, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"combination_rules[{index}].{field_name} is required."
                )
        if rule.verification_status != "unverified":
            raise ValueError(
                "This release cannot mark combination rules verified; "
                "source review and implementation are absent."
            )
        if not isinstance(rule.factors, tuple) or not rule.factors:
            raise ValueError(
                f"combination_rules[{index}].factors must be a non-empty tuple."
            )
        for factor_index, factor in enumerate(rule.factors):
            _require_finite(
                f"combination_rules[{index}].factors[{factor_index}]",
                factor,
            )
    if not project.foundation_layers:
        raise ValueError("At least one foundation layer must be supplied.")
    if not isinstance(project.foundation_layers, tuple):
        raise ValueError("foundation_layers must be a tuple.")
    for index, foundation_layer in enumerate(project.foundation_layers):
        if not isinstance(foundation_layer, FoundationLayerInput):
            raise TypeError(
                "Each foundation layer must be a FoundationLayerInput."
            )
        if (
            not isinstance(foundation_layer.description, str)
            or not foundation_layer.description.strip()
        ):
            raise ValueError(
                f"foundation_layers[{index}].description is required."
            )
        for field_name in (
            "thickness_m",
            "soil_unit_weight_kn_m3",
            "friction_angle_deg",
            "cohesion_kpa",
        ):
            _require_finite(
                f"foundation_layers[{index}].{field_name}",
                getattr(foundation_layer, field_name),
            )
        if foundation_layer.thickness_m <= 0:
            raise ValueError(
                f"foundation_layers[{index}].thickness_m must be positive."
            )
        if foundation_layer.soil_unit_weight_kn_m3 <= 0:
            raise ValueError(
                f"foundation_layers[{index}].soil_unit_weight_kn_m3 "
                "must be positive."
            )
        if not 0 < foundation_layer.friction_angle_deg < 90:
            raise ValueError(
                f"foundation_layers[{index}].friction_angle_deg must be "
                "between 0 and 90."
            )
        if foundation_layer.cohesion_kpa < 0:
            raise ValueError(
                f"foundation_layers[{index}].cohesion_kpa cannot be negative."
            )
    if not project.backfill_layers:
        raise ValueError("At least one backfill layer must be supplied.")
    if not isinstance(project.backfill_layers, tuple):
        raise ValueError("backfill_layers must be a tuple.")
    if len(project.backfill_layers) != 1:
        raise ValueError(
            "Only one homogeneous backfill layer is supported; layered-soil "
            "pressure is not implemented."
        )
    layer = project.backfill_layers[0]
    if not isinstance(layer, BackfillLayerInput):
        raise TypeError("Each backfill layer must be a BackfillLayerInput.")
    for field_name in (
        "thickness_m",
        "soil_unit_weight_kn_m3",
        "friction_angle_deg",
        "cohesion_kpa",
    ):
        _require_finite(
            f"backfill_layers[0].{field_name}",
            getattr(layer, field_name),
        )
    if layer.thickness_m < project.wall_height_m:
        raise ValueError(
            "The supplied homogeneous layer does not cover the retained "
            "wall height."
        )
    if layer.soil_unit_weight_kn_m3 <= 0:
        raise ValueError("Backfill soil unit weight must be greater than zero.")
    if not 0 < layer.friction_angle_deg < 90:
        raise ValueError("Backfill friction angle must be between 0 and 90.")
    if abs(layer.cohesion_kpa) > 1e-9:
        raise ValueError(
            "Cohesive-soil pressure is unsupported; cohesion cannot be "
            "silently ignored."
        )

    if project.bearing_input is not None:
        if not isinstance(project.bearing_input, BearingInput):
            raise TypeError("bearing_input must be a BearingInput.")
        _require_finite(
            "bearing_input.allowable_gross_pressure_kpa",
            project.bearing_input.allowable_gross_pressure_kpa,
        )
        if project.bearing_input.allowable_gross_pressure_kpa <= 0:
            raise ValueError(
                "User-supplied allowable bearing pressure must be positive."
            )
        if (
            not isinstance(project.bearing_input.source_reference, str)
            or not project.bearing_input.source_reference.strip()
        ):
            raise ValueError(
                "bearing_input.source_reference must identify the user's "
                "geotechnical source."
            )
    if project.economics is not None:
        if not isinstance(project.economics, EconomicInput):
            raise TypeError("economics must be an EconomicInput.")
        if (
            not isinstance(project.economics.currency, str)
            or not project.economics.currency.strip()
        ):
            raise ValueError("economics.currency is required.")
        for field_name in (
            "concrete_cost_per_m3",
            "excavation_cost_per_m3",
        ):
            value = getattr(project.economics, field_name)
            _require_finite(f"economics.{field_name}", value)
            if value < 0:
                raise ValueError(f"economics.{field_name} cannot be negative.")

    for constraints_name in ("construction_constraints", "site_constraints"):
        constraints = getattr(project, constraints_name)
        if not isinstance(constraints, tuple) or any(
            not isinstance(item, str) or not item.strip()
            for item in constraints
        ):
            raise ValueError(
                f"{constraints_name} must be a tuple of non-empty strings."
            )
        if constraints:
            raise ValueError(
                f"Non-empty {constraints_name} are not evaluated by the "
                "current scheme model; resolve them before comparing schemes."
            )


def _validate_foundation_thickness(name: str, thickness_m: float) -> None:
    _require_finite(f"{name}.foundation_thickness_m", thickness_m)
    if thickness_m <= 0:
        raise ValueError(f"{name}.foundation_thickness_m must be greater than zero.")


def _validate_foundation_concrete_weight(
    name: str,
    unit_weight_kn_m3: float,
) -> None:
    _require_finite(
        f"{name}.foundation_concrete_unit_weight_kn_m3",
        unit_weight_kn_m3,
    )
    if unit_weight_kn_m3 <= 0:
        raise ValueError(
            f"{name}.foundation_concrete_unit_weight_kn_m3 must be positive."
        )


def _calculate_direct_cost_proxy(
    project: ProjectInput,
    concrete_volume_m3_per_m: float,
    excavation_volume_m3_per_m: float,
) -> float | None:
    if project.economics is None:
        return None
    return (
        concrete_volume_m3_per_m * project.economics.concrete_cost_per_m3
        + excavation_volume_m3_per_m
        * project.economics.excavation_cost_per_m3
    )


def _validate_candidate_economic_inputs(
    name: str,
    *,
    construction_duration_days: float | None,
    construction_complexity_score: float | None,
    maintenance_present_value_per_m: float | None,
) -> None:
    for field_name, value in (
        ("construction_duration_days", construction_duration_days),
        ("construction_complexity_score", construction_complexity_score),
        ("maintenance_present_value_per_m", maintenance_present_value_per_m),
    ):
        if value is not None:
            _require_finite(f"{name}.{field_name}", value)
            if value < 0:
                raise ValueError(f"{name}.{field_name} cannot be negative.")
    if (
        construction_complexity_score is not None
        and not 0 <= construction_complexity_score <= 10
    ):
        raise ValueError(
            f"{name}.construction_complexity_score must be between 0 and 10."
        )


def _build_assessment(
    *,
    project: ProjectInput,
    name: str,
    scheme: str,
    base_width_m: float,
    foundation_thickness_m: float,
    concrete_volume_m3_per_m: float,
    forces: list[Force2D],
    active_pressure_coefficient: float,
    pressure_resultant_kn_per_m: float,
    supporting_parameters: tuple[str, ...],
    analysis_basis: str,
    construction_duration_days: float | None,
    construction_complexity_score: float | None,
    maintenance_present_value_per_m: float | None,
    stem_demands: tuple[float, float] | None = None,
    base_demands: tuple[float, float, float, float] | None = None,
) -> CandidateAssessment:
    force_system = calculate_force_system(forces, Point2D(0.0, 0.0))
    normal_force = -force_system.total_fy_kn_per_m
    overturning = calculate_overturning_stability_from_forces(forces)
    sliding = None
    resultant_x = None
    eccentricity = None
    q_toe = None
    q_heel = None
    full_compression_contact = None
    issues: list[str] = []
    bearing_check_passed = None

    if normal_force <= 0:
        issues.append("Net vertical force does not keep the base in compression.")
    else:
        sliding = calculate_sliding_stability(
            SlidingInput(
                normal_force_kn_per_m=normal_force,
                horizontal_force_kn_per_m=abs(
                    force_system.total_fx_kn_per_m
                ),
                base_friction_angle_deg=project.base_friction_angle_deg,
            )
        )
        resultant_x = -force_system.total_moment_kn_m_per_m / normal_force
        eccentricity = base_width_m / 2.0 - resultant_x
        q_toe = normal_force / base_width_m * (
            1.0 + 6.0 * eccentricity / base_width_m
        )
        q_heel = normal_force / base_width_m * (
            1.0 - 6.0 * eccentricity / base_width_m
        )
        full_compression_contact = abs(eccentricity) <= base_width_m / 6.0
        if not 0.0 <= resultant_x <= base_width_m:
            issues.append("Base resultant falls outside the foundation footprint.")
        if not full_compression_contact:
            issues.append(
                "The full-contact linear pressure trial includes tension; "
                "its pressures are not a valid contact solution."
            )
        if (
            project.bearing_input is not None
            and full_compression_contact
        ):
            bearing_check_passed = (
                max(q_toe, q_heel)
                <= project.bearing_input.allowable_gross_pressure_kpa
            )
            if not bearing_check_passed:
                issues.append(
                    "Maximum gross service pressure exceeds the user-supplied "
                    "gross allowable bearing pressure."
                )

    if overturning.overturning_moment_kn_m_per_m == 0:
        issues.append("No overturning moment was present in the selected loads.")
    if (
        overturning.overturning_moment_kn_m_per_m > 0
        and overturning.overturning_safety_factor < 1.0
    ):
        issues.append(
            "Available resisting moment is less than the applied overturning "
            "moment (raw mechanics ratio below 1.0)."
        )
    if sliding is not None and sliding.sliding_safety_factor < 1.0:
        issues.append(
            "Available base-friction resistance is less than horizontal "
            "demand (raw mechanics ratio below 1.0)."
        )

    eligible = (
        normal_force > 0
        and resultant_x is not None
        and 0.0 <= resultant_x <= base_width_m
        and full_compression_contact is True
        and sliding is not None
        and sliding.sliding_safety_factor >= 1.0
        and (
            overturning.overturning_moment_kn_m_per_m == 0
            or overturning.overturning_safety_factor >= 1.0
        )
        and bearing_check_passed is not False
    )
    if not eligible:
        issues.append(
            "Not eligible for the preliminary material-proxy recommendation."
        )

    foundation_volume = base_width_m * foundation_thickness_m
    return CandidateAssessment(
        name=name,
        scheme=scheme,
        concrete_volume_m3_per_m=concrete_volume_m3_per_m,
        foundation_concrete_volume_m3_per_m=foundation_volume,
        foundation_plan_area_m2_per_m=base_width_m,
        footprint_width_m=base_width_m,
        excavation_volume_proxy_m3_per_m=foundation_volume,
        active_pressure_coefficient=active_pressure_coefficient,
        earth_pressure_resultant_kn_per_m=pressure_resultant_kn_per_m,
        normal_force_kn_per_m=normal_force,
        sliding=sliding,
        overturning=overturning,
        resultant_x_from_toe_m=resultant_x,
        eccentricity_toward_toe_m=eccentricity,
        bearing_pressure_toe_kpa=q_toe,
        bearing_pressure_heel_kpa=q_heel,
        bearing_allowable_gross_pressure_kpa=(
            project.bearing_input.allowable_gross_pressure_kpa
            if project.bearing_input is not None
            else None
        ),
        bearing_source_reference=(
            project.bearing_input.source_reference
            if project.bearing_input is not None
            else None
        ),
        bearing_check_passed=bearing_check_passed,
        direct_cost_proxy=_calculate_direct_cost_proxy(
            project,
            concrete_volume_m3_per_m,
            foundation_volume,
        ),
        total_cost_proxy=(
            (
                _calculate_direct_cost_proxy(
                    project,
                    concrete_volume_m3_per_m,
                    foundation_volume,
                )
                + maintenance_present_value_per_m
            )
            if (
                project.economics is not None
                and maintenance_present_value_per_m is not None
            )
            else None
        ),
        construction_duration_days=construction_duration_days,
        construction_complexity_score=construction_complexity_score,
        maintenance_present_value_per_m=maintenance_present_value_per_m,
        stem_base_shear_kn_per_m=stem_demands[0] if stem_demands else None,
        stem_base_moment_kn_m_per_m=stem_demands[1] if stem_demands else None,
        toe_root_shear_kn_per_m=base_demands[0] if base_demands else None,
        toe_root_moment_kn_m_per_m=base_demands[1] if base_demands else None,
        heel_root_shear_kn_per_m=base_demands[2] if base_demands else None,
        heel_root_moment_kn_m_per_m=base_demands[3] if base_demands else None,
        force_system=force_system,
        full_compression_contact=full_compression_contact,
        eligible_for_material_proxy_ranking=eligible,
        screening_issues=tuple(dict.fromkeys(issues)),
        code_check_status="not_assessed",
        supporting_parameters=supporting_parameters,
        analysis_basis=analysis_basis,
    )


def _assess_gravity_scheme(
    project: ProjectInput,
    scheme: GravitySchemeInput,
    pressure: RankineResult,
) -> CandidateAssessment:
    if not isinstance(scheme, GravitySchemeInput):
        raise TypeError("gravity must be a GravitySchemeInput.")
    if not isinstance(scheme.name, str) or not scheme.name.strip():
        raise ValueError("Gravity candidate name is required.")
    if not isinstance(scheme.wall, GravityWallInput):
        raise TypeError("gravity.wall must be a GravityWallInput.")
    _validate_foundation_thickness(scheme.name, scheme.foundation_thickness_m)
    _validate_foundation_concrete_weight(
        scheme.name,
        scheme.foundation_concrete_unit_weight_kn_m3,
    )
    _validate_candidate_economic_inputs(
        scheme.name,
        construction_duration_days=scheme.construction_duration_days,
        construction_complexity_score=scheme.construction_complexity_score,
        maintenance_present_value_per_m=scheme.maintenance_present_value_per_m,
    )
    if abs(scheme.wall.height_m - project.wall_height_m) > 1e-9:
        raise ValueError("Gravity wall height must match the project height.")

    geometry = calculate_gravity_wall_geometry(scheme.wall)
    if geometry.rear_offset_m > 1e-9:
        raise ValueError(
            "The integrated Rankine comparison only supports a vertical "
            "back face for the gravity candidate."
        )
    footing_weight = (
        scheme.wall.base_width_m
        * scheme.foundation_thickness_m
        * scheme.foundation_concrete_unit_weight_kn_m3
    )
    forces = [
        Force2D(
            name="Gravity wall self-weight",
            fx_kn_per_m=0.0,
            fy_kn_per_m=-geometry.weight_kn_per_m,
            application_point=Point2D(
                geometry.centroid_x_m,
                scheme.foundation_thickness_m + geometry.centroid_y_m,
            ),
        ),
        Force2D(
            name="Foundation self-weight",
            fx_kn_per_m=0.0,
            fy_kn_per_m=-footing_weight,
            application_point=Point2D(
                scheme.wall.base_width_m / 2.0,
                scheme.foundation_thickness_m / 2.0,
            ),
        ),
        Force2D(
            name="Rankine active earth pressure",
            fx_kn_per_m=-pressure.total_resultant_kn_m,
            fy_kn_per_m=0.0,
            application_point=Point2D(
                scheme.wall.base_width_m,
                scheme.foundation_thickness_m
                + pressure.total_application_height_m,
            ),
        ),
    ]
    return _build_assessment(
        project=project,
        name=scheme.name,
        scheme="gravity",
        base_width_m=scheme.wall.base_width_m,
        foundation_thickness_m=scheme.foundation_thickness_m,
        concrete_volume_m3_per_m=geometry.area_m2
        + scheme.wall.base_width_m * scheme.foundation_thickness_m,
        forces=forces,
        active_pressure_coefficient=pressure.active_coefficient,
        pressure_resultant_kn_per_m=pressure.total_resultant_kn_m,
        supporting_parameters=(
            f"wall: H={scheme.wall.height_m:g} m, "
            f"B={scheme.wall.base_width_m:g} m, "
            f"top={scheme.wall.top_width_m:g} m, "
            f"front offset={scheme.wall.front_offset_m:g} m, "
            f"gamma={scheme.wall.unit_weight_kn_m3:g} kN/m3",
            f"foundation: thickness={scheme.foundation_thickness_m:g} m, "
            f"gamma={scheme.foundation_concrete_unit_weight_kn_m3:g} kN/m3",
        ),
        analysis_basis=(
            "Gravity wall and footing self-weight plus horizontal Rankine "
            "active pressure; no passive resistance, buried footing side-face "
            "pressure, or backfill over the wall."
        ),
        construction_duration_days=scheme.construction_duration_days,
        construction_complexity_score=scheme.construction_complexity_score,
        maintenance_present_value_per_m=scheme.maintenance_present_value_per_m,
    )


def _cantilever_internal_action_demands(
    *,
    project: ProjectInput,
    scheme: CantileverSchemeInput,
    pressure: RankineResult,
    toe_pressure_kpa: float,
    heel_pressure_kpa: float,
) -> tuple[tuple[float, float], tuple[float, float, float, float]]:
    """Compute cantilever stem and footing section demands from trial loads.

    Foundation actions use the linear full-contact pressure trial. If that
    trial includes tension, the reported actions remain diagnostic only.
    """

    layer = project.backfill_layers[0]
    height = scheme.height_m
    ka = pressure.active_coefficient
    stem_shear = pressure.total_resultant_kn_m
    stem_moment = ka * (
        layer.soil_unit_weight_kn_m3 * height**3 / 6.0
        + project.surcharge_kpa * height**2 / 2.0
    )

    slope = (
        heel_pressure_kpa - toe_pressure_kpa
    ) / scheme.base_width_m
    foundation_weight = (
        scheme.foundation_thickness_m
        * scheme.foundation_concrete_unit_weight_kn_m3
    )

    toe_length = scheme.toe_width_m
    toe_reaction = toe_pressure_kpa * toe_length + slope * toe_length**2 / 2.0
    toe_reaction_moment = (
        toe_pressure_kpa * toe_length**2 / 2.0
        + slope * toe_length**3 / 6.0
    )
    toe_demands = (
        toe_reaction - foundation_weight * toe_length,
        toe_reaction_moment - foundation_weight * toe_length**2 / 2.0,
    )

    heel_start = scheme.toe_width_m + scheme.stem_thickness_m
    heel_length = scheme.base_width_m - heel_start
    heel_root_pressure = toe_pressure_kpa + slope * heel_start
    heel_reaction = (
        heel_root_pressure * heel_length
        + slope * heel_length**2 / 2.0
    )
    heel_reaction_moment = (
        heel_root_pressure * heel_length**2 / 2.0
        + slope * heel_length**3 / 3.0
    )
    downwards_heel_pressure = (
        foundation_weight
        + layer.soil_unit_weight_kn_m3 * height
        + project.surcharge_kpa
    )
    heel_demands = (
        heel_reaction - downwards_heel_pressure * heel_length,
        heel_reaction_moment
        - downwards_heel_pressure * heel_length**2 / 2.0,
    )
    return (stem_shear, stem_moment), (
        toe_demands[0],
        toe_demands[1],
        heel_demands[0],
        heel_demands[1],
    )


def _assess_cantilever_scheme(
    project: ProjectInput,
    scheme: CantileverSchemeInput,
    pressure: RankineResult,
) -> CandidateAssessment:
    if not isinstance(scheme, CantileverSchemeInput):
        raise TypeError("cantilever must be a CantileverSchemeInput.")
    if not isinstance(scheme.name, str) or not scheme.name.strip():
        raise ValueError("Cantilever candidate name is required.")
    for field_name in (
        "height_m",
        "base_width_m",
        "toe_width_m",
        "stem_thickness_m",
        "foundation_thickness_m",
        "concrete_unit_weight_kn_m3",
        "foundation_concrete_unit_weight_kn_m3",
    ):
        _require_finite(
            f"cantilever.{field_name}",
            getattr(scheme, field_name),
        )
    if abs(scheme.height_m - project.wall_height_m) > 1e-9:
        raise ValueError("Cantilever wall height must match the project height.")
    _validate_foundation_thickness(scheme.name, scheme.foundation_thickness_m)
    if scheme.concrete_unit_weight_kn_m3 <= 0:
        raise ValueError("Concrete unit weight must be greater than zero.")
    _validate_foundation_concrete_weight(
        scheme.name,
        scheme.foundation_concrete_unit_weight_kn_m3,
    )
    _validate_candidate_economic_inputs(
        scheme.name,
        construction_duration_days=scheme.construction_duration_days,
        construction_complexity_score=scheme.construction_complexity_score,
        maintenance_present_value_per_m=scheme.maintenance_present_value_per_m,
    )
    if scheme.toe_width_m <= 0 or scheme.stem_thickness_m <= 0:
        raise ValueError("Cantilever toe and stem dimensions must be positive.")
    heel_width = (
        scheme.base_width_m - scheme.toe_width_m - scheme.stem_thickness_m
    )
    if heel_width <= 0:
        raise ValueError(
            "Cantilever base width must exceed toe width plus stem thickness."
        )

    concrete_base = (
        scheme.base_width_m * scheme.foundation_thickness_m
    )
    concrete_stem = scheme.stem_thickness_m * scheme.height_m
    stem_weight = concrete_stem * scheme.concrete_unit_weight_kn_m3
    base_weight = (
        concrete_base * scheme.foundation_concrete_unit_weight_kn_m3
    )
    heel_soil_weight = (
        heel_width
        * scheme.height_m
        * project.backfill_layers[0].soil_unit_weight_kn_m3
    )
    heel_surcharge_weight = heel_width * project.surcharge_kpa
    stem_x = scheme.toe_width_m + scheme.stem_thickness_m / 2.0
    heel_start = scheme.toe_width_m + scheme.stem_thickness_m
    forces = [
        Force2D(
            name="Cantilever stem self-weight",
            fx_kn_per_m=0.0,
            fy_kn_per_m=-stem_weight,
            application_point=Point2D(
                stem_x,
                scheme.foundation_thickness_m + scheme.height_m / 2.0,
            ),
        ),
        Force2D(
            name="Foundation self-weight",
            fx_kn_per_m=0.0,
            fy_kn_per_m=-base_weight,
            application_point=Point2D(
                scheme.base_width_m / 2.0,
                scheme.foundation_thickness_m / 2.0,
            ),
        ),
        Force2D(
            name="Backfill over heel",
            fx_kn_per_m=0.0,
            fy_kn_per_m=-heel_soil_weight,
            application_point=Point2D(
                heel_start + heel_width / 2.0,
                scheme.foundation_thickness_m + scheme.height_m / 2.0,
            ),
        ),
        Force2D(
            name="Uniform surcharge over heel",
            fx_kn_per_m=0.0,
            fy_kn_per_m=-heel_surcharge_weight,
            application_point=Point2D(
                heel_start + heel_width / 2.0,
                scheme.foundation_thickness_m + scheme.height_m,
            ),
        ),
        Force2D(
            name="Rankine active earth pressure",
            fx_kn_per_m=-pressure.total_resultant_kn_m,
            fy_kn_per_m=0.0,
            application_point=Point2D(
                heel_start,
                scheme.foundation_thickness_m
                + pressure.total_application_height_m,
            ),
        ),
    ]
    result = _build_assessment(
        project=project,
        name=scheme.name,
        scheme="cantilever",
        base_width_m=scheme.base_width_m,
        foundation_thickness_m=scheme.foundation_thickness_m,
        concrete_volume_m3_per_m=concrete_base + concrete_stem,
        forces=forces,
        active_pressure_coefficient=pressure.active_coefficient,
        pressure_resultant_kn_per_m=pressure.total_resultant_kn_m,
        supporting_parameters=(
            f"wall: H={scheme.height_m:g} m, B={scheme.base_width_m:g} m, "
            f"toe={scheme.toe_width_m:g} m, stem={scheme.stem_thickness_m:g} m, "
            f"gamma={scheme.concrete_unit_weight_kn_m3:g} kN/m3",
            f"foundation: thickness={scheme.foundation_thickness_m:g} m, "
            f"gamma={scheme.foundation_concrete_unit_weight_kn_m3:g} kN/m3",
        ),
        analysis_basis=(
            "Stem and footing self-weight, soil and uniform surcharge over "
            "the heel, and horizontal Rankine active pressure; no passive "
            "resistance, buried footing side-face pressure, or structural "
            "section checks."
        ),
        construction_duration_days=scheme.construction_duration_days,
        construction_complexity_score=scheme.construction_complexity_score,
        maintenance_present_value_per_m=scheme.maintenance_present_value_per_m,
    )
    if (
        result.bearing_pressure_toe_kpa is None
        or result.bearing_pressure_heel_kpa is None
    ):
        return result
    stem_demands, base_demands = _cantilever_internal_action_demands(
        project=project,
        scheme=scheme,
        pressure=pressure,
        toe_pressure_kpa=result.bearing_pressure_toe_kpa,
        heel_pressure_kpa=result.bearing_pressure_heel_kpa,
    )
    return CandidateAssessment(
        **{
            **result.__dict__,
            "stem_base_shear_kn_per_m": stem_demands[0],
            "stem_base_moment_kn_m_per_m": stem_demands[1],
            "toe_root_shear_kn_per_m": base_demands[0],
            "toe_root_moment_kn_m_per_m": base_demands[1],
            "heel_root_shear_kn_per_m": base_demands[2],
            "heel_root_moment_kn_m_per_m": base_demands[3],
        }
    )


def generate_gravity_candidates(
    project: ProjectInput,
    grid: GravityGeometryGrid,
) -> tuple[GravitySchemeInput, ...]:
    """Generate gravity candidates from user-authored discrete dimensions."""

    if not isinstance(grid, GravityGeometryGrid):
        raise TypeError("grid must be a GravityGeometryGrid.")
    dimensions = (
        grid.base_widths_m,
        grid.top_widths_m,
        grid.front_offsets_m,
        grid.foundation_thicknesses_m,
    )
    if any(not values for values in dimensions):
        raise ValueError("Every gravity geometry grid dimension must be non-empty.")
    if any(
        not isinstance(values, tuple)
        or any(not isinstance(value, (int, float)) or not isfinite(value)
               for value in values)
        for values in dimensions
    ):
        raise ValueError(
            "Gravity grid dimensions must be tuples of finite numeric values."
        )
    candidate_count = 1
    for values in dimensions:
        candidate_count *= len(values)
    if candidate_count > 1000:
        raise ValueError("At most 1000 gravity geometry candidates may be generated.")
    _require_finite("grid.wall_unit_weight_kn_m3", grid.wall_unit_weight_kn_m3)
    _require_finite(
        "grid.foundation_concrete_unit_weight_kn_m3",
        grid.foundation_concrete_unit_weight_kn_m3,
    )
    candidates = []
    for base, top, front, footing in product(*dimensions):
        if (
            base <= 0
            or top <= 0
            or front < 0
            or footing <= 0
            or abs(base - top - front) > 1e-9
        ):
            continue
        index = len(candidates) + 1
        candidates.append(
            GravitySchemeInput(
                name=(
                    f"G{index}-B{base:g}-T{top:g}-F{front:g}-"
                    f"D{footing:g}"
                ),
                wall=GravityWallInput(
                    height_m=project.wall_height_m,
                    base_width_m=base,
                    top_width_m=top,
                    front_offset_m=front,
                    unit_weight_kn_m3=grid.wall_unit_weight_kn_m3,
                ),
                foundation_thickness_m=footing,
                foundation_concrete_unit_weight_kn_m3=(
                    grid.foundation_concrete_unit_weight_kn_m3
                ),
            )
        )
    if not candidates:
        raise ValueError(
            "Gravity geometry grid produced no positive vertical-back-face candidates."
        )
    return tuple(candidates)


def generate_cantilever_candidates(
    project: ProjectInput,
    grid: CantileverGeometryGrid,
) -> tuple[CantileverSchemeInput, ...]:
    """Generate cantilever candidates from user-authored discrete dimensions."""

    if not isinstance(grid, CantileverGeometryGrid):
        raise TypeError("grid must be a CantileverGeometryGrid.")
    dimensions = (
        grid.base_widths_m,
        grid.toe_widths_m,
        grid.stem_thicknesses_m,
        grid.foundation_thicknesses_m,
    )
    if any(not values for values in dimensions):
        raise ValueError(
            "Every cantilever geometry grid dimension must be non-empty."
        )
    if any(
        not isinstance(values, tuple)
        or any(not isinstance(value, (int, float)) or not isfinite(value)
               for value in values)
        for values in dimensions
    ):
        raise ValueError(
            "Cantilever grid dimensions must be tuples of finite numeric values."
        )
    candidate_count = 1
    for values in dimensions:
        candidate_count *= len(values)
    if candidate_count > 1000:
        raise ValueError(
            "At most 1000 cantilever geometry candidates may be generated."
        )
    _require_finite(
        "grid.concrete_unit_weight_kn_m3",
        grid.concrete_unit_weight_kn_m3,
    )
    _require_finite(
        "grid.foundation_concrete_unit_weight_kn_m3",
        grid.foundation_concrete_unit_weight_kn_m3,
    )
    candidates = []
    for base, toe, stem, footing in product(*dimensions):
        if base <= 0 or toe <= 0 or stem <= 0 or footing <= 0:
            continue
        if base - toe - stem <= 0:
            continue
        index = len(candidates) + 1
        candidates.append(
            CantileverSchemeInput(
                name=f"C{index}-B{base:g}-T{toe:g}-S{stem:g}-D{footing:g}",
                height_m=project.wall_height_m,
                base_width_m=base,
                toe_width_m=toe,
                stem_thickness_m=stem,
                foundation_thickness_m=footing,
                concrete_unit_weight_kn_m3=grid.concrete_unit_weight_kn_m3,
                foundation_concrete_unit_weight_kn_m3=(
                    grid.foundation_concrete_unit_weight_kn_m3
                ),
            )
        )
    if not candidates:
        raise ValueError(
            "Cantilever geometry grid produced no positive-heel candidates."
        )
    return tuple(candidates)


def _as_candidate_tuple(
    candidates: object,
    candidate_type: type,
    name: str,
) -> tuple:
    if isinstance(candidates, candidate_type):
        return (candidates,)
    if isinstance(candidates, (str, bytes)):
        raise TypeError(f"{name} must be a candidate or iterable of candidates.")
    if not isinstance(candidates, Iterable):
        raise TypeError(f"{name} must be a candidate or iterable of candidates.")
    result = tuple(candidates)
    if not result:
        raise ValueError(f"At least one {name} candidate is required.")
    if any(not isinstance(candidate, candidate_type) for candidate in result):
        raise TypeError(f"All {name} items must be {candidate_type.__name__}.")
    return result


def compare_wall_schemes(
    project: ProjectInput,
    gravity: GravitySchemeInput | Iterable[GravitySchemeInput],
    cantilever: CantileverSchemeInput | Iterable[CantileverSchemeInput],
) -> SchemeComparison:
    """Validate project applicability and compare gravity/cantilever sections.

    The recommendation is deliberately limited to concrete-volume proxy
    ranking among candidates with positive base compression and a full-contact
    linear pressure distribution. It is not a cost optimum or code approval.
    """

    validate_project_input(project)
    gravity_candidates = _as_candidate_tuple(
        gravity, GravitySchemeInput, "gravity"
    )
    cantilever_candidates = _as_candidate_tuple(
        cantilever, CantileverSchemeInput, "cantilever"
    )
    if "gravity" not in project.wall_type_constraints:
        raise ValueError("Gravity candidates conflict with wall_type_constraints.")
    if "cantilever" not in project.wall_type_constraints:
        raise ValueError(
            "Cantilever candidates conflict with wall_type_constraints."
        )
    names = [
        candidate.name.strip()
        for candidate in (*gravity_candidates, *cantilever_candidates)
        if isinstance(candidate.name, str) and candidate.name.strip()
    ]
    if len(names) != len(gravity_candidates) + len(cantilever_candidates):
        raise ValueError("Every candidate must have a non-empty name.")
    if len(set(names)) != len(names):
        raise ValueError("Candidate names must be unique.")
    if len(names) > 1000:
        raise ValueError("At most 1000 geometry candidates may be compared.")
    layer = project.backfill_layers[0]
    pressure = calculate_rankine_active_pressure(
        RankineInput(
            height_m=project.wall_height_m,
            soil_unit_weight_kn_m3=layer.soil_unit_weight_kn_m3,
            friction_angle_deg=layer.friction_angle_deg,
            surcharge_kpa=project.surcharge_kpa,
        )
    )
    candidates = tuple(
        [
            _assess_gravity_scheme(project, scheme, pressure)
            for scheme in gravity_candidates
        ]
        + [
            _assess_cantilever_scheme(project, scheme, pressure)
            for scheme in cantilever_candidates
        ]
    )
    eligible = sorted(
        (
            candidate
            for candidate in candidates
            if candidate.eligible_for_material_proxy_ranking
        ),
        key=lambda candidate: (
            candidate.concrete_volume_m3_per_m,
            candidate.name,
        ),
    )
    material_ranking = tuple(candidate.name for candidate in eligible)
    costable = [
        candidate
        for candidate in candidates
        if candidate.eligible_for_material_proxy_ranking
        and candidate.direct_cost_proxy is not None
    ]
    include_maintenance = bool(costable) and all(
        candidate.maintenance_present_value_per_m is not None
        for candidate in costable
    )
    cost_ranking = tuple(
        candidate.name
        for candidate in sorted(
            costable,
            key=lambda candidate: (
                candidate.direct_cost_proxy
                + (
                    candidate.maintenance_present_value_per_m
                    if include_maintenance
                    else 0.0
                ),
                candidate.name,
            ),
        )
    )
    ranking = (
        cost_ranking if project.economics is not None else material_ranking
    )
    recommended = ranking[0] if ranking else None
    alternatives = tuple(name for name in ranking if name != recommended)
    if recommended is None:
        note = (
            "No candidate meets the preliminary full-compression contact "
            "screen; no economic recommendation is made."
        )
    else:
        note = (
            (
                "Provisional recommendation is based on user-entered concrete "
                "and excavation unit rates"
                + (
                    " and candidate maintenance present values"
                    if include_maintenance
                    else " only; maintenance was not uniformly supplied"
                )
                + " among candidates meeting the preliminary mechanics and "
                "contact screen."
                if project.economics is not None
                else "Provisional recommendation is based only on concrete "
                "volume among candidates meeting the preliminary mechanics "
                "and contact screen."
            )
            + " This is not a code-approved design or complete lifecycle-cost "
            "optimum."
        )
    return SchemeComparison(
        project_name=project.project_name,
        standard_edition=project.standard_edition,
        currency=(
            project.economics.currency if project.economics is not None else None
        ),
        applicability=(
            "Screening only: one dry, homogeneous, cohesionless backfill "
            "layer; level backfill; vertical retained face; uniform surcharge; "
            "no seismic action; Rankine active state assumed; base-friction "
            "sliding model."
        ),
        supporting_parameters=(
            f"engineering category: {project.engineering_category}",
            f"retained height: {project.wall_height_m:g} m",
            (
                "backfill: "
                f"{layer.thickness_m:g} m layer, "
                f"gamma={layer.soil_unit_weight_kn_m3:g} kN/m3, "
                f"phi={layer.friction_angle_deg:g} deg, "
                f"c={layer.cohesion_kpa:g} kPa"
            ),
            (
                "code references: "
                + (
                    "; ".join(project.code_references)
                    if project.code_references
                    else "none supplied; no clauses verified"
                )
            ),
            *(
                (
                    f"unverified combination rule: {rule.name}; "
                    f"reference: {rule.code_reference}, clause: "
                    f"{rule.clause_reference}; applicability: "
                    f"{rule.applicable_conditions}; factors: {rule.factors}; "
                    "not applied"
                )
                for rule in project.combination_rules
            ),
            f"backfill slope: {project.backfill_slope_deg:g} deg",
            (
                f"uniform surcharge: {project.surcharge_kpa:g} kPa; "
                "groundwater: confirmed absent"
            ),
            (
                f"seismic: {project.seismic_enabled}; foundation profile: "
                + "; ".join(
                    (
                        f"{index + 1}) {foundation_layer.description}, "
                        f"{foundation_layer.thickness_m:g} m, "
                        f"gamma={foundation_layer.soil_unit_weight_kn_m3:g} "
                        f"kN/m3, phi={foundation_layer.friction_angle_deg:g} "
                        f"deg, c={foundation_layer.cohesion_kpa:g} kPa"
                    )
                    for index, foundation_layer in enumerate(
                        project.foundation_layers
                    )
                )
                + f"; interface friction angle: "
                f"{project.base_friction_angle_deg:g} deg"
            ),
            (
                "construction constraints: "
                + (", ".join(project.construction_constraints) or "none reported")
            ),
            (
                "site constraints: "
                + (", ".join(project.site_constraints) or "none reported")
            ),
        ),
        combination_status=(
            "not_applied: no verified and implemented code combination "
            "rules or clauses are available; formal mode is blocked"
        ),
        unassessed_checks=(
            "code load combinations and acceptance limits",
            (
                "bearing capacity (no user-supplied allowable gross pressure)"
                if project.bearing_input is None
                else (
                    "bearing capacity beyond comparison with the user-supplied "
                    "gross allowable service pressure"
                )
            ),
            "global stability",
            "settlement and deformation",
            "groundwater and drainage",
            "seismic actions",
            "layered or cohesive backfill",
            "counterfort and semi-gravity alternatives (no calculators)",
            "internal structural actions and reinforcement",
            "construction-stage stability",
            "cost, duration, and lifecycle maintenance",
        ),
        candidates=candidates,
        economic_ranking=ranking,
        ranking_basis=(
            (
                "User-entered concrete and excavation unit cost, plus "
                "maintenance present value only when provided for every "
                "eligible candidate; candidates failing preliminary "
                "mechanics/contact or supplied bearing check are excluded."
                if project.economics is not None
                else "Concrete volume per metre only, ascending; candidates "
                "failing the preliminary mechanics/contact screen or supplied "
                "bearing check are excluded."
            )
        ),
        recommended_scheme=recommended,
        alternative_schemes=alternatives,
        recommendation_note=note,
        geometry_candidates_generated=len(candidates),
        cost_ranking_basis=(
            (
                "User-entered concrete and excavation rates plus user-entered "
                "maintenance present value for every eligible candidate."
                if include_maintenance
                else "User-entered concrete and excavation rates; maintenance "
                "not uniformly supplied and therefore excluded."
            )
            if project.economics is not None
            else "Not available: no unit-cost inputs were supplied."
        ),
        cost_ranking=cost_ranking,
    )
