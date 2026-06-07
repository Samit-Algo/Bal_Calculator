#!/usr/bin/env python3
"""Streamlit UI: type an address, see the indicative BAL on a map.

Run:
    pip install -e .            # installs the bal_screening package + deps
    streamlit run app/streamlit_app.py
Then open the URL it prints (usually http://localhost:8501).
"""

import base64
import os
import tempfile

import streamlit as st

from bal_screening.service import BalAssessmentService
from bal_screening.visualization.map_renderer import BAL_COLOUR, save_map

st.set_page_config(page_title="BAL Screening (NSW)", page_icon="🔥", layout="wide")

_service = BalAssessmentService()


@st.cache_data(show_spinner=False)
def run_assessment(address: str) -> dict:
    """Cached so the same address isn't re-fetched on every rerun."""
    return _service.assess(address).to_dict()


# ---------------- sidebar ----------------
with st.sidebar:
    st.header("How it works")
    st.markdown(
        "- **Address → coordinate**: OpenStreetMap geocoder\n"
        "- **Vegetation + distance**: NSW SVTM map (official)\n"
        "- **Slope**: SRTM elevation (≈30 m)\n"
        "- **Bushfire-prone check**: NSW BFPL map (official)\n"
        "- **FDI**: fixed at 100 for NSW (AS 3959)"
    )
    st.divider()
    st.caption(
        "Screening estimate only. Slope is coarse on steep terrain and "
        "vegetation class is map-based — high-risk sites must be confirmed "
        "by a BPAD-accredited assessor."
    )


# ---------------- main ----------------
st.title("🔥 Bushfire Attack Level — NSW screening tool")
st.caption("Enter an address. The tool fetches official NSW map data live and estimates the BAL.")

col_in, col_btn = st.columns([5, 1])
address = col_in.text_input("Property address",
                            "1 Echo Point Road, Katoomba NSW, Australia",
                            label_visibility="collapsed")
go = col_btn.button("Assess", type="primary", width="stretch")

if go and address.strip():
    try:
        with st.spinner("Fetching official map data (vegetation, slope, bushfire-prone)… ~10s"):
            result = run_assessment(address.strip())
    except Exception as e:
        st.error(f"Couldn't assess that address: {e}")
        st.stop()

    bal = result.get("ESTIMATED_BAL", "BAL-LOW")
    colour = BAL_COLOUR.get(bal, "#555")
    gov = result.get("governing_case")

    # result header
    c1, c2, c3 = st.columns(3)
    c1.markdown(
        f"**Estimated BAL**<br>"
        f"<span style='font-size:2.2rem;font-weight:800;color:{colour}'>{bal}</span>",
        unsafe_allow_html=True)
    c2.metric("Bushfire-prone land", "Yes" if result.get("bushfire_prone_land") else "No")
    c3.metric("Governing vegetation",
              f"{gov['as3959_class']} @ {gov['distance_m']} m" if gov else "none ≤ 100 m")

    # interactive map (reuse save_map -> standalone HTML -> embed)
    tmp = os.path.join(tempfile.gettempdir(), "bal_map_app.html")
    save_map(result, tmp)
    with open(tmp, encoding="utf-8") as f:
        html_doc = f.read()
    data_uri = "data:text/html;base64," + base64.b64encode(html_doc.encode("utf-8")).decode("ascii")
    st.iframe(data_uri, height=560)
    st.caption("Switch to an aerial basemap (top-right of the map) to see the vegetation dots over real tree cover.")

    # vegetation finds table
    finds = result.get("classified_veg_found", [])
    if finds:
        st.subheader("Vegetation found within 100 m")
        st.dataframe(
            [{"Direction": v["bearing"], "Distance (m)": v["distance_m"],
              "PCT ID": v.get("pct_id"), "PCT name": v.get("pct_name"),
              "AS 3959 class": v["as3959_class"], "NSW formation": v["nsw_formation"],
              "Slope (°)": v["slope_deg"], "BAL here": v["bal"]} for v in finds],
            width="stretch", hide_index=True)
    else:
        st.info("No classified vegetation within 100 m of this point — consistent with BAL-LOW.")

    with st.expander("Raw assessment JSON (all inputs + provenance)"):
        st.json(result)

    st.caption(result.get("_disclaimer", ""))

elif go:
    st.warning("Please enter an address.")
