# grower-web-map Examples

Run against an initialized data-pipeline runtime:

```bash
export DATA_PIPELINE_DATA_ROOT=/home/coder/my-farm-advisor-routine

"${DATA_PIPELINE_DATA_ROOT}/data-pipeline/.venv/bin/python" \
  "${DATA_PIPELINE_DATA_ROOT}/data-pipeline/src/scripts/generate_grower_map.py" \
  --grower-slug il-north-grower

"${DATA_PIPELINE_DATA_ROOT}/data-pipeline/.venv/bin/python" \
  "${DATA_PIPELINE_DATA_ROOT}/data-pipeline/src/scripts/generate_grower_map.py" \
  --grower-slug iowa-north-grower
```

Open the output HTML files in a browser.
