# RetainingWall AI

The repository currently contains preliminary mechanics engines and a
project-level screening workflow. The new comparison API and CLI preserve the
existing engine inputs and functions.

## Run the screening CLI

With Python 3.10 or later, from the repository root:

```powershell
python -m retaining_wall_ai examples/screening_case.json
```

Emit the complete machine-readable result instead:

```powershell
python -m retaining_wall_ai examples/screening_case.json --format json
```

Provide a JSON object with `project`, `gravity`, and `cantilever` entries. The
example file documents the input shape. The project requires an explicit
backfill layer list, groundwater state (`null` means confirmed absent for this
model), seismic state, foundation strata, base friction angle, constraints,
and specified code edition. Non-empty construction/site constraints currently
block comparison because they are not mapped to candidate feasibility.
`wall_type_constraints` must list supported types. Gravity and cantilever
entries can be individual candidates, candidate arrays, or finite discrete
`grid` objects; the generators retain only supported geometry and cap each
scheme at 1,000 generated candidates. Optional `bearing_input` accepts only a
user-supplied gross allowable service pressure and its source. Optional
`economics` accepts user concrete/excavation rates; candidate records may
add construction duration, a user-defined 0–10 complexity score, and
maintenance present value (all monetary inputs use `economics.currency`).
No default price, bearing resistance, or design factor is supplied. Optional
`combination_rules` records citation, clause,
applicability, and entered factors for audit, but are always `unverified` and
never applied by the current release.

## Current scope and safety boundary

The comparison supports one dry, homogeneous, cohesionless backfill layer,
horizontal ground, vertical retained faces, a uniform surcharge, and no
seismic loading. Unsupported groundwater, multiple layers, cohesion, sloping
backfill, and seismic action are rejected rather than approximated. Gravity
and cantilever sections use explicit user-supplied dimensions. Rankine active
state is assumed; counterfort and semi-gravity schemes have no calculators and
are not offered. Foundation strata are recorded but are not used to infer
bearing resistance.

Reported sliding and overturning ratios are raw mechanics results. A candidate
is excluded from recommendations when the resisting-to-demand ratio is below
1.0, the base resultant is outside the footprint, the full-contact trial
includes tension, or supplied allowable pressure is exceeded. These are
mechanics/contact screens, not code safety factors. No code
load combinations, acceptance factors, normative clauses, or safety thresholds
are applied. Formal mode is blocked. Base pressures are a full-contact linear
trial only; capacity is compared only when an explicitly sourced gross
allowable service pressure is supplied, and is not inferred from soil
properties. Cantilever stem/base internal action demands are calculated from
the entered load model and trial pressure distribution; reinforcement and
strength capacity are not checked. Global stability, settlement, drainage,
construction stages, and structural reinforcement remain unassessed. With
user costs supplied, direct cost ranking uses the stated concrete/excavation
rates, plus maintenance only when present for every eligible candidate;
otherwise it excludes maintenance from the ranking. With no unit rates, the
ranking falls back to concrete volume. Duration and complexity remain reported
inputs, not cost weights. This is not an absolute cost optimum or a design
approval.

No Streamlit application or existing command-line interface was present in the
baseline. This CLI provides a usable text report without implying that
unverified code checks have been completed.

## Tests

Run the existing standard-library test suite with:

```powershell
python -m unittest discover -s tests -v
```
