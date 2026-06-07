"""Render a BAL assessment result (the public dict) onto an interactive folium map.

Draws, exactly as the original ``bal_map.py``:
  * the building location (coloured by the estimated BAL)
  * the 100 m assessment ring
  * every classified vegetation find, coloured by AS 3959 class, with a popup
  * a line from the building to each find; the governing one is highlighted red
  * switchable basemaps: street (OpenStreetMap), Esri aerial, NSW SIX aerial
"""

from __future__ import annotations

import json
import sys
from typing import Any

import folium

# Colour for the final BAL badge / building marker.
BAL_COLOUR: dict[str, str] = {
    "BAL-LOW": "#2e7d32", "BAL-12.5": "#f9a825", "BAL-19": "#ef6c00",
    "BAL-29": "#e8590c", "BAL-40": "#c62828", "BAL-FZ": "#4a0e0e",
}
# Colour for each AS 3959 vegetation class.
VEG_COLOUR: dict[str, str] = {
    "forest": "#1b5e20", "rainforest": "#00695c", "woodland": "#7cb342",
    "shrubland": "#ef6c00", "scrub": "#8d6e63", "grassland": "#fdd835",
}

DEFAULT_OUT_HTML = "bal_map.html"


def build_map(result: dict[str, Any]) -> folium.Map:
    """Build and return the folium map for a result dict (without writing to disk)."""
    lat = result["coordinate"]["lat"]
    lon = result["coordinate"]["lon"]
    bal = result.get("ESTIMATED_BAL", "BAL-LOW")
    prone = result.get("bushfire_prone_land")
    gov = result.get("governing_case")

    m = folium.Map(location=[lat, lon], zoom_start=17, tiles=None, control_scale=True)

    # --- basemaps (user can switch top-right) ---
    folium.TileLayer("OpenStreetMap", name="Street map").add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri", name="Aerial (Esri)").add_to(m)
    folium.TileLayer(
        tiles="https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="© NSW Spatial Services (SIX)", name="Aerial (NSW SIX)").add_to(m)

    # --- 100 m assessment ring ---
    folium.Circle([lat, lon], radius=100, color="#333", weight=1,
                  fill=True, fill_opacity=0.05,
                  popup="100 m assessment zone (AS 3959)").add_to(m)

    # --- lines + vegetation markers ---
    gov_key = (gov["lat"], gov["lon"]) if gov else None
    for v in result.get("classified_veg_found", []):
        vlat, vlon = v["lat"], v["lon"]
        is_gov = gov_key == (vlat, vlon)
        folium.PolyLine([[lat, lon], [vlat, vlon]],
                        color="#c62828" if is_gov else "#888",
                        weight=4 if is_gov else 1.5,
                        opacity=0.9 if is_gov else 0.5).add_to(m)
        pct_line = (f"PCT ID: {v['pct_id']}"
                    + (f" — {v['pct_name']}" if v.get('pct_name') else "") + "<br>"
                    ) if v.get('pct_id') else ""
        popup = folium.Popup(
            f"<b>{v['as3959_class'].title()}</b><br>"
            f"{v.get('nsw_formation','')}<br>"
            f"{pct_line}"
            f"Direction: {v['bearing']}<br>"
            f"Distance: {v['distance_m']} m<br>"
            f"Slope: {v['slope_deg']}&deg;<br>"
            f"BAL here: <b>{v['bal']}</b>", max_width=260)
        folium.CircleMarker(
            [vlat, vlon], radius=9 if is_gov else 6,
            color="#000" if is_gov else VEG_COLOUR.get(v["as3959_class"], "#555"),
            weight=2 if is_gov else 1,
            fill=True, fill_color=VEG_COLOUR.get(v["as3959_class"], "#999"),
            fill_opacity=0.9, popup=popup,
            tooltip=f"{v['as3959_class']} @ {v['distance_m']} m {v['bearing']}").add_to(m)

    # --- building marker (coloured by final BAL) ---
    badge = BAL_COLOUR.get(bal, "#555")
    building_popup = folium.Popup(
        f"<b>{result.get('address','Site')}</b><br>"
        f"Estimated BAL: <b style='color:{badge}'>{bal}</b><br>"
        f"Bushfire-prone land: {prone}<br>"
        f"FDI: {result.get('input_1_FDI')}<br>"
        + (f"Governing: {gov['as3959_class']} at {gov['distance_m']} m {gov['bearing']}"
           if gov else "No classified vegetation within 100 m"), max_width=300)
    folium.Marker([lat, lon], popup=building_popup, tooltip="Assessed site",
                  icon=folium.Icon(color="red", icon="home", prefix="fa")).add_to(m)

    # --- legend + result badge (simple HTML overlay) ---
    legend = f"""
    <div style="position:fixed; bottom:24px; left:24px; z-index:9999;
        background:white; padding:12px 14px; border:1px solid #ccc; border-radius:8px;
        font-family:sans-serif; font-size:13px; box-shadow:0 1px 4px rgba(0,0,0,.2)">
      <div style="font-weight:700; margin-bottom:6px">Estimated BAL:
        <span style="color:{badge}">{bal}</span></div>
      <div style="font-size:11px; color:#666; margin-bottom:8px">Screening estimate — verify with AS 3959</div>
      <div><span style="color:#1b5e20">&#9679;</span> forest &nbsp;
           <span style="color:#7cb342">&#9679;</span> woodland</div>
      <div><span style="color:#ef6c00">&#9679;</span> shrubland &nbsp;
           <span style="color:#fdd835">&#9679;</span> grassland</div>
      <div style="margin-top:4px"><span style="color:#c62828">&#9644;</span> governing direction</div>
    </div>"""
    m.get_root().html.add_child(folium.Element(legend))  # type: ignore[attr-defined]

    folium.LayerControl(collapsed=False).add_to(m)
    return m


def save_map(result: dict[str, Any], out_html: str = DEFAULT_OUT_HTML) -> str:
    """Build the map for ``result`` and write it to ``out_html``; return the path."""
    m = build_map(result)
    m.save(out_html)
    return out_html


DEMO = {
    "address": "1 Echo Point Road, Katoomba NSW, Australia",
    "coordinate": {"lat": -33.7282765, "lon": 150.3103457},
    "bushfire_prone_land": True,
    "input_1_FDI": 100,
    "classified_veg_found": [
        {"bearing": "S", "distance_m": 30, "lat": -33.72895, "lon": 150.31035,
         "nsw_formation": "Dry Sclerophyll Forests (Shrubby sub-formation)",
         "as3959_class": "forest", "slope_deg": 12.0, "bal": "BAL-29"},
        {"bearing": "SW", "distance_m": 50, "lat": -33.72861, "lon": 150.30982,
         "nsw_formation": "Grassy Woodlands", "as3959_class": "woodland",
         "slope_deg": 4.0, "bal": "BAL-19"},
        {"bearing": "N", "distance_m": 40, "lat": -33.72791, "lon": 150.31035,
         "nsw_formation": "Grasslands", "as3959_class": "grassland",
         "slope_deg": 1.0, "bal": "BAL-LOW"},
    ],
    "governing_case": {"bearing": "S", "distance_m": 30, "as3959_class": "forest",
                       "slope_deg": 12.0, "lat": -33.72895, "lon": 150.31035},
    "ESTIMATED_BAL": "BAL-29",
}


def main() -> None:
    """CLI parity with the original: ``map_renderer result.json`` or ``--demo``."""
    if len(sys.argv) > 1 and sys.argv[1] != "--demo":
        with open(sys.argv[1], encoding="utf-8") as f:
            result = json.load(f)
    else:
        result = DEMO
    out = save_map(result, DEFAULT_OUT_HTML)
    print(f"wrote {out} — open it in a browser")


if __name__ == "__main__":
    main()
