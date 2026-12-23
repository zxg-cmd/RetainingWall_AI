"""JSON-file command line entry point for project-level screening."""

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from retaining_wall_ai.design.assessment import (
    BackfillLayerInput,
    BearingInput,
    CantileverSchemeInput,
    CantileverGeometryGrid,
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
    render_comparison_json,
    render_comparison_report,
)
from retaining_wall_ai.engines.gravity_wall.geometry import GravityWallInput


def _read_inputs(path: Path):
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("Input JSON must be an object.")
    if set(data) != {"project", "gravity", "cantilever"}:
        raise ValueError(
            "Input JSON must contain exactly: project, gravity, cantilever."
        )
    project_data = dict(data["project"])
    if "project_name" not in project_data:
        raise ValueError("project.project_name is required.")
    layers = project_data.get("backfill_layers")
    if not isinstance(layers, list):
        raise ValueError("project.backfill_layers must be a JSON array.")
    project_data["backfill_layers"] = tuple(
        BackfillLayerInput(**layer) for layer in layers
    )
    foundation_layers = project_data.get("foundation_layers")
    if not isinstance(foundation_layers, list):
        raise ValueError("project.foundation_layers must be a JSON array.")
    project_data["foundation_layers"] = tuple(
        FoundationLayerInput(**layer) for layer in foundation_layers
    )
    for key in ("construction_constraints", "site_constraints"):
        values = project_data.get(key)
        if not isinstance(values, list):
            raise ValueError(f"project.{key} must be a JSON array.")
        project_data[key] = tuple(values)
    if "wall_type_constraints" in project_data:
        project_data["wall_type_constraints"] = tuple(
            project_data["wall_type_constraints"]
        )
    if "code_references" in project_data:
        project_data["code_references"] = tuple(project_data["code_references"])
    if "combination_rules" in project_data:
        if not isinstance(project_data["combination_rules"], list):
            raise ValueError("project.combination_rules must be a JSON array.")
        project_data["combination_rules"] = tuple(
            CombinationRuleInput(
                **{
                    **rule,
                    "factors": tuple(rule["factors"]),
                }
            )
            for rule in project_data["combination_rules"]
        )
    if project_data.get("bearing_input") is not None:
        if not isinstance(project_data["bearing_input"], dict):
            raise ValueError("project.bearing_input must be an object.")
        project_data["bearing_input"] = BearingInput(
            **project_data["bearing_input"]
        )
    if project_data.get("economics") is not None:
        if not isinstance(project_data["economics"], dict):
            raise ValueError("project.economics must be an object.")
        project_data["economics"] = EconomicInput(**project_data["economics"])
    project = ProjectInput(**project_data)

    gravity = _read_gravity(project, data["gravity"])
    cantilever = _read_cantilever(project, data["cantilever"])
    return project, gravity, cantilever


def _read_grid_dimension_values(grid_data: dict, keys: tuple[str, ...]) -> dict:
    result = dict(grid_data)
    for key in keys:
        if key not in result or not isinstance(result[key], list):
            raise ValueError(f"Geometry grid {key} must be a JSON array.")
        result[key] = tuple(result[key])
    return result


def _read_gravity(project, data):
    if isinstance(data, list):
        if not data:
            raise ValueError("gravity candidate list must not be empty.")
        return tuple(_read_gravity(project, item) for item in data)
    if not isinstance(data, dict):
        raise ValueError("gravity must be an object or candidate array.")
    if "grid" in data:
        if set(data) != {"grid"}:
            raise ValueError("A gravity grid object must contain only 'grid'.")
        grid_data = _read_grid_dimension_values(
            data["grid"],
            (
                "base_widths_m",
                "top_widths_m",
                "front_offsets_m",
                "foundation_thicknesses_m",
            ),
        )
        return generate_gravity_candidates(
            project, GravityGeometryGrid(**grid_data)
        )
    gravity_data = dict(data)
    if not isinstance(gravity_data.get("wall"), dict):
        raise ValueError("gravity.wall must be an object.")
    gravity_wall = GravityWallInput(**gravity_data.pop("wall"))
    return GravitySchemeInput(wall=gravity_wall, **gravity_data)


def _read_cantilever(project, data):
    if isinstance(data, list):
        if not data:
            raise ValueError("cantilever candidate list must not be empty.")
        return tuple(_read_cantilever(project, item) for item in data)
    if not isinstance(data, dict):
        raise ValueError("cantilever must be an object or candidate array.")
    if "grid" in data:
        if set(data) != {"grid"}:
            raise ValueError(
                "A cantilever grid object must contain only 'grid'."
            )
        grid_data = _read_grid_dimension_values(
            data["grid"],
            (
                "base_widths_m",
                "toe_widths_m",
                "stem_thicknesses_m",
                "foundation_thicknesses_m",
            ),
        )
        return generate_cantilever_candidates(
            project, CantileverGeometryGrid(**grid_data)
        )
    return CantileverSchemeInput(**data)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Screen and compare gravity and cantilever retaining walls."
    )
    parser.add_argument("input_json", type=Path, help="Project input JSON file")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Report format (default: text)",
    )
    args = parser.parse_args(argv)
    try:
        project, gravity, cantilever = _read_inputs(args.input_json)
        comparison = compare_wall_schemes(project, gravity, cantilever)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        print(f"Input/design error: {error}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(render_comparison_json(comparison))
    else:
        print(render_comparison_report(comparison))
    return 0
