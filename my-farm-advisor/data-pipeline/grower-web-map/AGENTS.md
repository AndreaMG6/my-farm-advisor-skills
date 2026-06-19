# grower-web-map Agent Instructions

## Purpose

This subskill generates lightweight interactive HTML web maps for each existing grower in the data-pipeline runtime. It reads the farm-level `field_boundaries.geojson` and produces a self-contained Leaflet map with field polygons, click-to-inspect metadata, and a zoom-to-field sidebar list.

## Safe edit scope

Edits should stay in this folder and its children. Do not change parent data-pipeline scripts, sibling subskills, or root policy.

## Read first

Read `GUIDE.md` first for the workflow overview.

## Runtime contract

- Set `DATA_PIPELINE_DATA_ROOT` to the runtime root before running.
- The script resolves the grower data tree from the runtime root.
- Output HTML is written to `growers/<grower-slug>/derived/reports/<grower-slug>_field_map.html`.

## Run commands

```bash
export DATA_PIPELINE_DATA_ROOT=/absolute/path/to/runtime

# Generate map for a specific grower
"${DATA_PIPELINE_DATA_ROOT}/data-pipeline/.venv/bin/python" \
  "${DATA_PIPELINE_DATA_ROOT}/data-pipeline/src/scripts/generate_grower_map.py" \
  --grower-slug <grower-slug>
```

## Local validation

Run for an existing grower and confirm the HTML file is created and opens in a browser.
