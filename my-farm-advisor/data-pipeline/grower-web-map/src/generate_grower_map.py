#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ height:100%; font-family:system-ui,-apple-system,sans-serif; }}
#wrapper {{ display:flex; height:100%; }}
#sidebar {{ width:280px; background:#f8fafc; border-right:1px solid #e2e8f0; display:flex; flex-direction:column; flex-shrink:0; }}
#sidebar h2 {{ font-size:1rem; padding:14px 12px 8px; color:#1e293b; }}
#sidebar .grower-meta {{ padding:0 12px 10px; font-size:0.8rem; color:#64748b; border-bottom:1px solid #e2e8f0; }}
#sidebar .field-list {{ flex:1; overflow-y:auto; padding:6px 0; }}
#sidebar .field-item {{ padding:8px 12px; cursor:pointer; border-bottom:1px solid #f1f5f9; font-size:0.85rem; display:flex; align-items:center; gap:8px; }}
#sidebar .field-item:hover {{ background:#e2e8f0; }}
#sidebar .field-item .swatch {{ width:14px; height:14px; border-radius:3px; flex-shrink:0; border:1px solid #94a3b8; }}
#sidebar .field-item .fname {{ font-weight:500; color:#1e293b; }}
#sidebar .field-item .fdetail {{ font-size:0.75rem; color:#64748b; }}
#map {{ flex:1; }}
.map-title {{ background:rgba(255,255,255,0.92); padding:8px 16px; border-radius:6px; box-shadow:0 1px 5px rgba(0,0,0,0.2); font-size:1rem; font-weight:600; color:#1e293b; }}
.legend-nlcd {{ background:white; padding:8px 12px; border-radius:6px; box-shadow:0 1px 5px rgba(0,0,0,0.2); font-size:0.78rem; line-height:1.7; max-height:260px; overflow-y:auto; margin-bottom:6px; }}
.legend-nlcd h4 {{ margin:0 0 4px; font-size:0.82rem; color:#1e293b; }}
.legend-nlcd .row {{ display:flex; align-items:center; gap:6px; }}
.legend-nlcd .swatch {{ width:13px; height:13px; border-radius:2px; border:1px solid #94a3b8; flex-shrink:0; }}
</style>
</head>
<body>
<div id="wrapper">
<div id="sidebar">
  <h2>{grower_display}</h2>
  <div class="grower-meta">{farm_display} &middot; {county}, {state}<br>{field_count} fields &middot; {total_acres:.1f} acres</div>
  <div class="field-list" id="field-list">
    {field_list_items}
  </div>
</div>
<div id="map"></div>
</div>
<script>
const fieldData = {geojson_data};
const map = L.map('map');
L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
  maxZoom: 18, maxNativeZoom: 18,
  attribution: '&copy; Esri, Maxar, Earthstar Geographics'
}}).addTo(map);

L.tileLayer.wms('https://www.mrlc.gov/geoserver/nlcd/ows', {{
  layers: 'nlcd_2019_land_cover_l48_20210604',
  format: 'image/png', transparent: true, opacity: 0.6,
  attribution: 'NLCD 2019 &mdash; USGS/MRLC'
}}).addTo(map);

const titleCtrl = L.control({{ position: 'topleft' }});
titleCtrl.onAdd = function() {{
  const div = L.DomUtil.create('div', 'map-title');
  div.textContent = '{farm_display} \u2014 Field Map';
  return div;
}};
titleCtrl.addTo(map);

const colors = {colors_json};
const allBounds = [];

function fieldStyle(feature) {{
  const idx = feature.properties._idx % colors.length;
  return {{ color: '#fff', weight: 1.5, fillColor: colors[idx], fillOpacity: 0.55 }};
}}

const fields = L.geoJSON(fieldData, {{
  style: fieldStyle,
  onEachFeature: function(feat, layer) {{
    const p = feat.properties;
    const popupHtml = '<table style="font-size:0.85rem;border-collapse:collapse">' +
      '<tr><td style="padding:2px 8px 2px 0;color:#64748b">Grower</td><td style="font-weight:500">' + p._grower + '</td></tr>' +
      '<tr><td style="padding:2px 8px 2px 0;color:#64748b">Farm</td><td style="font-weight:500">' + p._farm + '</td></tr>' +
      '<tr><td style="padding:2px 8px 2px 0;color:#64748b">Field</td><td style="font-weight:500">' + p.field_id + '</td></tr>' +
      '<tr><td style="padding:2px 8px 2px 0;color:#64748b">Crop</td><td>' + (p.crop_name || '—') + '</td></tr>' +
      '<tr><td style="padding:2px 8px 2px 0;color:#64748b">Acres</td><td>' + (p.area_acres ? p.area_acres.toFixed(1) : '—') + '</td></tr>' +
      '<tr><td style="padding:2px 8px 2px 0;color:#64748b">County</td><td>' + (p.county_name || '—') + '</td></tr>' +
      '</table>';
    layer.bindPopup(popupHtml);
    allBounds.push(layer.getBounds());
  }}
}}).addTo(map);

map.fitBounds(L.featureGroup(allBounds).getBounds().pad(0.08));

function zoomToField(idx) {{
  const layer = Object.values(fields.getLayers())[idx];
  if (layer) map.fitBounds(layer.getBounds().pad(0.15));
  document.querySelectorAll('.field-item').forEach(el => el.style.background = '');
  const item = document.querySelector(`.field-item[data-idx="${{idx}}"]`);
  if (item) {{ item.style.background = '#dbeafe'; item.scrollIntoView({{ block: 'nearest' }}); }}
}}

const nlcdLegend = L.control({{ position: 'bottomright' }});
nlcdLegend.onAdd = function() {{
  const div = L.DomUtil.create('div', 'legend-nlcd');
  div.innerHTML = '<h4>Land Cover (NLCD 2019)</h4>' +
    [
      [11, 'Open Water', '#466b9f'],
      [21, 'Developed, Open', '#dec5c5'],
      [22, 'Developed, Low', '#d99282'],
      [23, 'Developed, Medium', '#eb0000'],
      [24, 'Developed, High', '#ab0000'],
      [31, 'Barren Land', '#b3ac9f'],
      [41, 'Deciduous Forest', '#68ab5f'],
      [42, 'Evergreen Forest', '#1c5f2c'],
      [43, 'Mixed Forest', '#b5c58f'],
      [52, 'Shrub/Scrub', '#ccba7d'],
      [71, 'Grassland/Herbaceous', '#dfddc1'],
      [81, 'Pasture/Hay', '#d78a4e'],
      [82, 'Cultivated Crops', '#ecb871'],
      [90, 'Woody Wetlands', '#67ced6'],
      [95, 'Emergent Herb. Wetlands', '#352e8c']
    ].map(function(c) {{
      return '<div class="row"><span class="swatch" style="background:' + c[2] + '"></span>' + c[1] + '</div>';
    }}).join('');
  return div;
}};
nlcdLegend.addTo(map);
</script>
</body>
</html>"""


_COLORS = [
    "#2563eb", "#16a34a", "#d97706", "#dc2626", "#7c3aed",
    "#0891b2", "#be185d", "#65a30d", "#ca8a04", "#0d9488",
]


def _slug_to_display(slug: str) -> str:
    return slug.replace("-", " ").title()


def _grower_data_root() -> Path:
    raw = os.environ.get("DATA_PIPELINE_DATA_ROOT")
    if not raw:
        raw = str(Path(__file__).resolve().parents[2])
    return Path(raw).expanduser().resolve()


def _runtime_base() -> Path:
    return _grower_data_root() / "data-pipeline"


def _growers_root() -> Path:
    return _runtime_base() / "growers"


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _find_farm_slugs(grower_root: Path) -> list[str]:
    farms_dir = grower_root / "farms"
    if not farms_dir.exists():
        return []
    return sorted(p.name for p in farms_dir.iterdir() if p.is_dir())


def generate_grower_map(
    grower_slug: str,
    farm_slug: str | None = None,
    output_path: str | None = None,
) -> Path:
    growers_root = _growers_root()
    grower_root = growers_root / grower_slug
    grower_meta = _load_json(grower_root / "grower.json")

    if farm_slug is None:
        slugs = _find_farm_slugs(grower_root)
        if not slugs:
            raise ValueError(f"No farms found for grower '{grower_slug}'")
        farm_slug = slugs[0]
        if len(slugs) > 1:
            print(
                f"Multiple farms found for {grower_slug}, using first: {farm_slug}",
                file=sys.stderr,
            )

    farm_root = grower_root / "farms" / farm_slug
    farm_meta = _load_json(farm_root / "farm.json")
    boundary_path = farm_root / "boundary" / "field_boundaries.geojson"

    if not boundary_path.exists():
        raise FileNotFoundError(
            f"Field boundaries not found: {boundary_path}"
        )

    geojson = json.loads(boundary_path.read_text(encoding="utf-8"))
    features = geojson.get("features", [])

    grower_display = grower_meta.get("display_name") or _slug_to_display(grower_slug)
    farm_display = farm_meta.get("display_name") or _slug_to_display(farm_slug)
    state = farm_meta.get("state", "")
    country = farm_meta.get("country", "")

    county_name = ""
    total_acres = 0.0

    for i, feat in enumerate(features):
        props = feat.get("properties", {})
        props["_idx"] = i
        props["_grower"] = grower_display
        props["_farm"] = farm_display
        total_acres += props.get("area_acres", 0) or 0
        if not county_name:
            county_name = props.get("county_name", "")

    field_list_items = []
    for i, feat in enumerate(features):
        props = feat.get("properties", {})
        fid = props.get("field_id", f"field-{i}")
        ac = props.get("area_acres", 0)
        crop = props.get("crop_name", "")
        color = _COLORS[i % len(_COLORS)]
        detail = f"{ac:.1f} ac" if ac else ""
        if crop and crop != "farmland":
            detail += f" &middot; {crop}" if detail else crop
        field_list_items.append(
            f'<div class="field-item" data-idx="{i}" onclick="zoomToField({i})">'
            f'<span class="swatch" style="background:{color}"></span>'
            f'<div><div class="fname">{fid}</div>'
            f'<div class="fdetail">{detail}</div></div></div>'
        )

    geojson_json = json.dumps(geojson)
    colors_json = json.dumps(_COLORS)

    title = f"{grower_display} — Field Map"
    html = _HTML_TEMPLATE.format(
        title=title,
        grower_display=grower_display,
        farm_display=farm_display,
        county=county_name or state,
        state=state,
        field_count=len(features),
        total_acres=total_acres,
        field_list_items="\n    ".join(field_list_items),
        geojson_data=geojson_json,
        colors_json=colors_json,
    )

    if output_path:
        out = Path(output_path)
    else:
        reports_dir = grower_root / "derived" / "reports"
        out = reports_dir / f"{grower_slug}_field_map.html"

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a grower-level interactive web map from pipeline field boundaries."
    )
    parser.add_argument(
        "--grower-slug", required=True, help="Grower slug (e.g. il-north-grower)"
    )
    parser.add_argument(
        "--farm-slug",
        default=None,
        help="Farm slug (defaults to first farm for the grower)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output HTML path (default: growers/<grower>/derived/reports/<grower>_field_map.html)",
    )
    args = parser.parse_args()

    out = generate_grower_map(
        grower_slug=args.grower_slug,
        farm_slug=args.farm_slug,
        output_path=args.output,
    )
    print(f"Map generated: {out}")


if __name__ == "__main__":
    main()
