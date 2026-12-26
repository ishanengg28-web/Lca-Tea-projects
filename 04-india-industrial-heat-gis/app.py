import json
import urllib.request
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="India Industrial Heat Electrification Map",
    layout="wide"
)

# --- 1. CACHED DATA LOADERS ---
@st.cache_data
def load_data():
    excel_file = Path(__file__).parent / "India_Industrial_Heat_LCOH.xlsx"
    df_s = pd.read_excel(excel_file, sheet_name="02_State_LCOH_Model")
    df_c = pd.read_excel(excel_file, sheet_name="03_Cluster_Pins")

    for col in ["Grid_HT_Tariff", "Solar_OA_Tariff"]:
        df_s[col] = (
            df_s[col].astype(str)
            .str.replace("₹", "", regex=False).str.replace(",", "", regex=False)
            .str.replace("(", "-", regex=False).str.replace(")", "", regex=False)
            .astype(float)
        )
    return df_s, df_c

@st.cache_data
def load_geojson():
    url = "https://raw.githubusercontent.com/datameet/maps/master/website/docs/data/geojson/states.geojson"
    with urllib.request.urlopen(url) as r:
        gj = json.loads(r.read().decode("utf-8"))
    props = gj["features"][0]["properties"]
    key = next((k for k in ["ST_NM", "st_nm", "NAME_1", "name"] if k in props), list(props.keys())[0])
    return gj, f"properties.{key}"

df_states, df_clusters = load_data()
india_geojson, feature_id_key = load_geojson()

# --- 2. SIDEBAR CONTROLS (LIVE SENSITIVITY) ---
st.sidebar.header("⚙️ Model Assumptions")

scenario = st.sidebar.radio(
    "Comparison Scenario",
    ["vs. Coal Boiler (Solar OA)", "vs. PNG Boiler (Grid Power)"]
)

cop = st.sidebar.slider("Heat Pump COP", min_value=2.0, max_value=3.8, value=2.8, step=0.1)
coal_price = st.sidebar.slider("Industrial Coal Price (₹/tonne)", 5000, 11000, 7750, 250)
png_price = st.sidebar.slider("Industrial PNG Price (₹/SCM)", 45.0, 80.0, 61.5, 1.5)
oa_discount = st.sidebar.slider("Policy Lever: OA Charge Waiver (₹/kWh)", 0.0, 2.5, 0.0, 0.25)

st.sidebar.markdown("---")
st.sidebar.caption("Basis: 1.0 MWth load (6,000 hrs/yr = 21,600 GJ/yr), 10% WACC, 15-yr life, FY 2026–27 SERC Tariffs.")

# --- 3. DYNAMIC LCOH RECALCULATION ---
ANNUAL_GJ = 21600.0
CRF = 0.131474  # 10% WACC, 15 yrs
HP_FIXED_PER_GJ = (35_000_000 * CRF + 700_000) / ANNUAL_GJ
BOILER_FIXED_PER_GJ = (8_000_000 * CRF + 240_000) / ANNUAL_GJ

coal_lcoh = BOILER_FIXED_PER_GJ + ((coal_price / 1000.0) / (4.5 * 0.70)) * 277.78
png_lcoh = BOILER_FIXED_PER_GJ + (png_price / (10.5 * 0.88)) * 277.78

df = df_states.copy()
df["Adj_Solar_OA"] = (df["Solar_OA_Tariff"] - oa_discount).clip(lower=3.15)
df["HP_LCOH_SolarOA"] = HP_FIXED_PER_GJ + (df["Adj_Solar_OA"] * 277.78 / cop)
df["HP_LCOH_Grid"] = HP_FIXED_PER_GJ + (df["Grid_HT_Tariff"] * 277.78 / cop)

df["Savings_Coal"] = coal_lcoh - df["HP_LCOH_SolarOA"]
df["Savings_PNG"] = png_lcoh - df["HP_LCOH_Grid"]

# --- 4. HEADER & KPI CARDS ---
st.title("India Industrial Heat Electrification (<200°C) Viability Map")
st.caption("FY 2026–27 State-Level LCOH & Open Access Policy Simulator | 10 Industrial States & 19 Manufacturing Clusters")

is_coal = scenario.startswith("vs. Coal")
active_col = "Savings_Coal" if is_coal else "Savings_PNG"
viable_count = int((df[active_col] > 0).sum())
best_row = df.loc[df[active_col].idxmax()]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Economically Viable States", f"{viable_count} / {len(df)}")
c2.metric("Top State", best_row["State_Name"], f"+₹{best_row[active_col]:.1f}/GJ")
c3.metric("Baseline Fossil LCOH", f"₹{(coal_lcoh if is_coal else png_lcoh):.1f}/GJ")
c4.metric("Active Heat Pump COP", f"{cop:.1f}")

# --- 5. BUILD MAP ---
if is_coal:
    hover_text = (
        "<b>" + df["State_Name"] + "</b><br>"
        "Savings vs Coal (Solar OA): <b>₹" + df["Savings_Coal"].round(1).astype(str) + "/GJ</b><br>"
        "HP LCOH (Solar OA): ₹" + df["HP_LCOH_SolarOA"].round(1).astype(str) + "/GJ<br>"
        "Adj. Solar OA Tariff: ₹" + df["Adj_Solar_OA"].round(2).astype(str) + "/kWh"
    )
    colorscale = [[0.0, "#B91C1C"], [0.35, "#F59E0B"], [0.5, "#FEF3C7"], [0.75, "#10B981"], [1.0, "#065F46"]]
    zmin, zmax, zmid = -120, 120, 0
else:
    hover_text = (
        "<b>" + df["State_Name"] + "</b><br>"
        "Savings vs PNG (Grid): <b>₹" + df["Savings_PNG"].round(1).astype(str) + "/GJ</b><br>"
        "HP LCOH (Grid): ₹" + df["HP_LCOH_Grid"].round(1).astype(str) + "/GJ<br>"
        "Grid HT Tariff: ₹" + df["Grid_HT_Tariff"].round(2).astype(str) + "/kWh"
    )
    colorscale = "Tealgrn"
    zmin, zmax, zmid = None, None, None

cluster_hover = (
    "<b>" + df_clusters["Cluster_Name"] + "</b> (" + df_clusters["State_Name"] + ")<br>"
    "Sector: " + df_clusters["Sector"] + "<br>"
    "Temp Band: " + df_clusters["Primary_Temp_Band"] + "<br>"
    "Dominant Fuel: " + df_clusters["Dominant_Fuel"]
)

fig = go.Figure()
fig.add_trace(go.Choroplethmap(
    geojson=india_geojson,
    featureidkey=feature_id_key,
    locations=df["State_Name"],
    z=df[active_col],
    colorscale=colorscale,
    zmin=zmin, zmax=zmax, zmid=zmid,
    marker_opacity=0.82,
    marker_line_width=1.2,
    marker_line_color="#1E293B",
    colorbar=dict(title="Savings (₹/GJ)", orientation="h", x=0.5, y=0.04, len=0.45, thickness=12),
    text=hover_text,
    hoverinfo="text"
))

fig.add_trace(go.Scattermap(
    lat=df_clusters["Latitude"], lon=df_clusters["Longitude"],
    mode="markers", marker=dict(size=12, color="white", opacity=0.9),
    hoverinfo="skip", showlegend=False
))
fig.add_trace(go.Scattermap(
    lat=df_clusters["Latitude"], lon=df_clusters["Longitude"],
    mode="markers", marker=dict(size=7, color="#0F172A"),
    text=cluster_hover, hoverinfo="text", showlegend=False
))

fig.update_layout(
    map_style="carto-positron",
    map_zoom=4.2,
    map_center={"lat": 21.5, "lon": 80.5},
    margin=dict(l=0, r=0, t=10, b=0),
    height=680
)

st.plotly_chart(fig, use_container_width=True)
