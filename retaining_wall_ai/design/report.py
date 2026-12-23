"""Human-readable preliminary comparison report."""

from dataclasses import asdict
import json
from math import isfinite
from typing import Any

from retaining_wall_ai.design.assessment import SchemeComparison


def _json_safe(value: Any) -> Any:
    if isinstance(value, float) and not isfinite(value):
        if value > 0:
            return "Infinity"
        if value < 0:
            return "-Infinity"
        return "NaN"
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def comparison_to_dict(comparison: SchemeComparison) -> dict[str, Any]:
    """Return a JSON-safe full comparison, preserving explicit infinity labels."""

    return _json_safe(asdict(comparison))


def render_comparison_json(comparison: SchemeComparison) -> str:
    """Serialize the complete comparison using strict JSON (no NaN tokens)."""

    return json.dumps(
        comparison_to_dict(comparison),
        ensure_ascii=False,
        indent=2,
        allow_nan=False,
    )


def render_comparison_report(comparison: SchemeComparison) -> str:
    """Render a concise Markdown report without implying code approval."""

    lines = [
        f"# Retaining-wall screening: {comparison.project_name}",
        "",
        f"**Mode:** screening only  ",
        f"**Specified code edition:** {comparison.standard_edition} "
        "(not independently verified)",
        "",
        f"**Applicability:** {comparison.applicability}",
        "",
        "## Supporting parameters",
        "",
    ]
    lines.extend(f"- {parameter}" for parameter in comparison.supporting_parameters)
    lines.extend(
        [
            "",
            "## Candidate comparison",
            "",
            "| Candidate | Concrete (m3/m) | Foundation concrete (m3/m) | "
            "Footprint width (m) | Excavation proxy (m3/m) | "
            "Ka | Rankine Pa (kN/m) | Sliding FS* | Overturning FS* | "
            "e toward toe (m) | Toe/heel pressure trial (kPa) | "
            "Bearing source/status | Cost proxy | Code status |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|",
        ]
    )
    for candidate in comparison.candidates:
        sliding = (
            "not available"
            if candidate.sliding is None
            else f"{candidate.sliding.sliding_safety_factor:.3f}"
        )
        eccentricity = (
            "not available"
            if candidate.eccentricity_toward_toe_m is None
            else f"{candidate.eccentricity_toward_toe_m:.3f}"
        )
        pressures = (
            "not available"
            if candidate.bearing_pressure_toe_kpa is None
            else (
                f"{candidate.bearing_pressure_toe_kpa:.2f} / "
                f"{candidate.bearing_pressure_heel_kpa:.2f}"
            )
        )
        bearing = (
            "not supplied"
            if candidate.bearing_allowable_gross_pressure_kpa is None
            else (
                f"{candidate.bearing_allowable_gross_pressure_kpa:.2f} kPa; "
                f"{'pass' if candidate.bearing_check_passed else 'fail'}; "
                f"{candidate.bearing_source_reference}"
            )
        )
        contact = (
            "not assessed"
            if candidate.full_compression_contact is None
            else (
                "full compression"
                if candidate.full_compression_contact
                else "tension in full-contact trial"
            )
        )
        cost = (
            "not available"
            if (
                candidate.direct_cost_proxy is None
                and candidate.total_cost_proxy is None
            )
            else (
                f"{(candidate.total_cost_proxy if candidate.total_cost_proxy is not None else candidate.direct_cost_proxy):.2f} "
                f"{comparison.currency or '(currency unspecified)'}"
            )
        )
        lines.append(
            "| {name} | {concrete:.3f} | {foundation:.3f} | {footprint:.3f} "
            "| {excavation:.3f} | {ka:.4f} | {pressure:.2f} | "
            "{sliding} | {overturning:.3f} | "
            "{eccentricity} | {pressures} | {bearing} | {cost} | {code} |".format(
                name=candidate.name.replace("|", "\\|"),
                concrete=candidate.concrete_volume_m3_per_m,
                foundation=candidate.foundation_concrete_volume_m3_per_m,
                footprint=candidate.footprint_width_m,
                excavation=candidate.excavation_volume_proxy_m3_per_m,
                ka=candidate.active_pressure_coefficient,
                pressure=candidate.earth_pressure_resultant_kn_per_m,
                sliding=sliding,
                overturning=(
                    candidate.overturning.overturning_safety_factor
                ),
                eccentricity=eccentricity,
                pressures=pressures,
                bearing=(f"{bearing}; {contact}"),
                cost=cost,
                code=candidate.code_check_status,
            )
        )
    lines.extend(
        [
            "",
            "### Candidate section inputs",
            "",
        ]
    )
    for candidate in comparison.candidates:
        lines.append(f"- **{candidate.name}:**")
        lines.append(f"  - force model: {candidate.analysis_basis}")
        lines.append(
            "  - construction duration: "
            + (
                f"{candidate.construction_duration_days:g} days"
                if candidate.construction_duration_days is not None
                else "not supplied"
            )
        )
        lines.append(
            "  - user-defined construction complexity score (0-10): "
            + (
                f"{candidate.construction_complexity_score:g}"
                if candidate.construction_complexity_score is not None
                else "not supplied"
            )
        )
        lines.append(
            "  - user-entered maintenance present value per metre: "
            + (
                f"{candidate.maintenance_present_value_per_m:.2f} "
                f"{comparison.currency or '(currency unspecified)'}"
                if candidate.maintenance_present_value_per_m is not None
                else "not supplied"
            )
        )
        if candidate.scheme == "cantilever":
            stem_shear = (
                "not available"
                if candidate.stem_base_shear_kn_per_m is None
                else f"{candidate.stem_base_shear_kn_per_m:.3f} kN/m"
            )
            stem_moment = (
                "not available"
                if candidate.stem_base_moment_kn_m_per_m is None
                else f"{candidate.stem_base_moment_kn_m_per_m:.3f} kN·m/m"
            )
            toe_shear = (
                "not available"
                if candidate.toe_root_shear_kn_per_m is None
                else f"{candidate.toe_root_shear_kn_per_m:.3f} kN/m"
            )
            toe_moment = (
                "not available"
                if candidate.toe_root_moment_kn_m_per_m is None
                else f"{candidate.toe_root_moment_kn_m_per_m:.3f} kN·m/m"
            )
            heel_shear = (
                "not available"
                if candidate.heel_root_shear_kn_per_m is None
                else f"{candidate.heel_root_shear_kn_per_m:.3f} kN/m"
            )
            heel_moment = (
                "not available"
                if candidate.heel_root_moment_kn_m_per_m is None
                else f"{candidate.heel_root_moment_kn_m_per_m:.3f} kN·m/m"
            )
            lines.extend(
                [
                    (
                        "  - stem base demand (not a strength check): "
                        f"V={stem_shear}, M={stem_moment}"
                    ),
                    (
                        "  - base slab root demand (linear contact trial; "
                        "not a strength check): toe "
                        f"V={toe_shear}, M={toe_moment}; "
                        f"heel V={heel_shear}, M={heel_moment}"
                    ),
                ]
            )
        lines.extend(
            f"  - {parameter}"
            for parameter in candidate.supporting_parameters
        )
    lines.extend(
        [
            "",
            r"\* Safety factors are raw mechanics ratios, not code-combination "
            "results and have no pass/fail threshold applied.",
            "",
            "### Screening issues",
            "",
        ]
    )
    for candidate in comparison.candidates:
        lines.append(f"- **{candidate.name}:**")
        if candidate.screening_issues:
            lines.extend(f"  - {issue}" for issue in candidate.screening_issues)
        else:
            lines.append("  - No preliminary contact-screen issue identified.")
    lines.extend(
        [
            "",
            "## Economic comparison and recommendation",
            "",
            f"**Ranking basis:** {comparison.ranking_basis}",
            "",
            f"**Cost ranking basis:** {comparison.cost_ranking_basis}",
            "",
            f"**Cost ranking:** "
            f"{', '.join(comparison.cost_ranking) or 'not available'}",
            "",
            (
                f"**Provisional recommendation:** "
                f"{comparison.recommended_scheme or 'none'}"
            ),
            (
                "**Alternative(s):** "
                + (", ".join(comparison.alternative_schemes) or "none ranked")
            ),
            "",
            comparison.recommendation_note,
            "",
            "Foundation plan area is a footprint proxy. Excavation volume "
            "assumes vertical-sided excavation to the footing thickness and "
            "is not a construction quantity. Cost ranking uses only the "
            "explicitly supplied rates and uniformly supplied maintenance "
            "values; unweighted duration and complexity are shown for context, "
            "not converted to invented cost factors.",
            "",
            "## Code traceability and unassessed items",
            "",
            f"**Combination status:** {comparison.combination_status}",
            "",
            "No normative clause has been verified or applied. The supplied "
            "edition is recorded for traceability only; formal design mode is "
            "blocked until applicable clauses, combinations, and criteria are "
            "verified.",
            "",
        ]
    )
    lines.extend(f"- Not assessed: {check}" for check in comparison.unassessed_checks)
    lines.extend(
        [
            "",
            "This screening is not a construction design or safety approval. "
            "Have a qualified geotechnical/structural engineer verify the "
            "model assumptions, code clauses, design loads, foundation "
            "resistance, global stability, serviceability, drainage, and "
            "construction stages.",
        ]
    )
    return "\n".join(lines)
