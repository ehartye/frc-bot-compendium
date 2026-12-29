# Whole-robot archetypes (`archetype-search/v1`)

`tools/archetypes.py` groups historical robots into four-slot morphological families and checks whether proposed mechanism combinations and performance targets were co-packaged on a single robot before a chosen season cutoff.

It reads `data/seasons/` and `data/robots/` directly. No SQLite index, embeddings, network access, or third-party packages are needed.

## CLI usage

Run from the repository root with Python 3.14 or newer:

```sh
python -B -X utf8 tools/discovery.py archetypes --json <<'EOF'
{
  "schema": "archetype-search/v1",
  "before": 2026,
  "piece": {"shape": "sphere", "diameter_mm": 241.3},
  "conditions": ["floor", "driving"],
  "knees": {"drive_m_s": 4.2, "unload_s_per_piece": 0.5},
  "proposals": [
    {"id": "combo-a", "mechanisms": ["roller-contact", "flywheel-launcher"], "targets": {"drive_m_s": 4.0}}
  ]
}
EOF
```

The command reads one UTF-8 JSON object on `stdin` and writes one UTF-8 JSON object on `stdout` (`allow_nan=False`).

## Request fields

| Field | Required | Notes |
|---|---|---|
| `schema` | yes | `"archetype-search/v1"` |
| `before` | yes | Integer year `1000..9999`. Strictly excludes `season >= before` from all seasons, robots, clusters, metrics, and statistics. |
| `grades` | no | Nonempty list of `A`–`E` (default `["A", "B", "C"]`; echoed in `request`). |
| `limit` | no | Integer `1..12` (default `5`; echoed in `request`). |
| `piece` | yes | Nonempty object with text keys (`shape`, `compliance`, `material`) and/or positive finite numeric keys (`diameter_mm`, `outer_diameter_mm`, `inner_diameter_mm`, `length_mm`, `width_mm`, `height_mm`, `thickness_mm`, `mass_kg`). |
| `tolerances` | no | Positive finite absolute tolerances keyed by numeric keys present in `piece`. Defaults to `max(0.1 * abs(target), 0.01)`. |
| `conditions` | no | Up to 16 lowercase hyphenated slugs matched against mechanism `engineering.conditions` and `engineering.problems`. |
| `knees` | no | Target thresholds from `drive_m_s`, `throughput_per_s`, `intake_s_per_piece`, `unload_s_per_piece`, `hopper_capacity`, `climb_s`, `lift_m`, `max_height_m`, `mass_kg`. Echoed unchanged; if `unload_s_per_piece` is present without `throughput_per_s`, `1 / unload_s_per_piece` is derived internally for `knee_comparisons`. |
| `proposals` | no | Up to 10 objects with unique nonblank `id` and at least one nonempty `mechanisms`, `patterns`, or `targets`. |

## Four-slot signature

Each robot is assigned a `family_id` of the form `acquire+storage+deliver+endgame`:

- **acquire**: `dual-intake`, `roller-intake`, `gripper-intake`, or `passive-or-station`
- **storage**: `bulk-hopper`, `serial-path`, or `direct-hold`
- **deliver**: `turret-launcher`, `fixed-or-hood-launcher`, `elevator-placer`, `arm-linkage-placer`, or `low-dump-or-push`
- **endgame**: `multi-stage-climb`, `winch-or-hook-climb`, or `no-climb-or-park`

When `piece.shape` matches zero robots before `before`, the response sets `shape_fallback_used: true`, records an `exact_shape_matches: 0` notice in `gaps`, and falls back to dimensional, mass, and compliance similarity (`shape_matched: false`). If zero robots exist before `before`, `families` is empty and no fallback runs.

## Evidence separation and co-packaging checks

Only metrics on mechanisms whose `engineering.evidence.grade` is in `request.grades` and whose facts carry public HTTP(S) citations are included.

- `free-speed` and `drive-gear-spec` populate `drive_spec_m_s` with `spec_only: true` and are never mixed into measured/reported `drive_m_s`.
- `cad-z` populates `cad_z_m` with `cad_component_only: true` and is never treated as whole-robot `max_height_m`.
- `playback-shot-gap` converts to `throughput_per_s` (`1 / gap_s`) with `source_metric: "playback-shot-gap"`.
- `exemplars[].metrics` stores `{key: {"value": number, "unit": string}}` plus any `spec_only`, `cad_component_only`, or `source_metric` flag.
- Each proposal receives `co_packaging_status`: `supported_single_robot`, `split_across_robots`, `exceeds_historical_band`, or `insufficient_historical_metrics`. Target checks use tolerance factors `drive_m_s >= 0.95*t`, `throughput_per_s >= 0.90*t`, `hopper_capacity >= 0.90*t`, `climb_s <= 1.10*t`, `mass_kg <= 1.05*t`, and `lift_m >= 0.95*t`.
