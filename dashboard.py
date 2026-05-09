import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="SYS.MONITOR // DELAYS", layout="wide", page_icon="⬛")

# CSS Minimalista B/N
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;700&display=swap');
    html, body, [class*="css"] { font-family: 'JetBrains Mono', monospace !important; }
    div[data-testid="metric-container"] {
        border: 1px solid #ffffff; background-color: #050505; padding: 15px; border-radius: 0px; box-shadow: 4px 4px 0px #ffffff;
    }
    h1, h2, h3 { text-transform: uppercase; letter-spacing: 2px; border-bottom: 1px solid #444444; padding-bottom: 10px; }
    .status-box { border: 1px solid #ffffff; padding: 15px; background-color: #000000; margin-bottom: 20px; text-align: center; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.title("⬛ CORE_MONITOR // FLIGHT_DELAYS & WEATHER")

DATA_FILE = "dashboard_data.json"
if not os.path.exists(DATA_FILE):
    st.warning("⚠️ DATA NOT FOUND. EXECUTE MPI PIPELINE.")
    st.stop()

with open(DATA_FILE, "r") as f:
    data = json.load(f)

analysis = data.get("analysis_questions", {})
cities = data.get("city_data", {})
df = pd.DataFrame.from_dict(cities, orient="index").reset_index()

# ----------------- SECCIÓN DE RETRASOS -----------------
st.header("SYS.01 // DELAY_TELEMETRY")

# Métricas Principales de Retraso
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("AVG_GLOBAL_DELAY", f"{df['avg_delay'].mean():.1f} MIN")
with c2:
    st.metric("MAX_DELAY_NODE", f"{df.loc[df['avg_delay'].idxmax()]['index'].upper()}")
with c3:
    st.metric("LOW_VIS_IMPACT", f"+{analysis.get('avg_delay_low_visibility', 0) - analysis.get('avg_delay_normal_visibility', 0):.1f} MIN")
with c4:
    st.metric("WEATHER_CORR", f"{analysis.get('corr_precip_delay', 0):.2f}")

st.markdown("<br>", unsafe_allow_html=True)

# Gráfica de Retrasos por Ciudad
bw_colors = ['#ffffff', '#bbbbbb', '#777777', '#333333']

col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("DELAY_TIME_BY_NODE")
    fig_delays = px.bar(df, x="index", y="avg_delay", 
                      text_auto='.1f',
                      color="index", 
                      color_discrete_sequence=bw_colors)
    fig_delays.update_layout(
        plot_bgcolor='black', paper_bgcolor='black', font=dict(color='white'),
        xaxis=dict(showgrid=False, title=""), yaxis=dict(showgrid=True, gridcolor='#333333', title="MINUTES"),
        showlegend=False, margin=dict(l=0, r=0, t=30, b=0)
    )
    st.plotly_chart(fig_delays, use_container_width=True)

with col_right:
    st.subheader("WEATHER_IMPACT_SCORE")
    # Un gráfico simple de barras horizontales para visibilidad vs precipitación
    impact_df = pd.DataFrame({
        "FACTOR": ["VISIBILITY_LOW", "PRECIPITATION_HIGH", "WIND_STRESS"],
        "IMPACT": [analysis.get('avg_delay_low_visibility', 0), analysis.get('corr_precip_delay', 0)*100, df['wind_speed'].mean()]
    })
    fig_impact = px.bar(impact_df, y="FACTOR", x="IMPACT", orientation='h', color_discrete_sequence=['#ffffff'])
    fig_impact.update_layout(
        plot_bgcolor='black', paper_bgcolor='black', font=dict(color='white'),
        xaxis=dict(showgrid=True, gridcolor='#333333'), yaxis=dict(showgrid=False),
        margin=dict(l=0, r=0, t=30, b=0)
    )
    st.plotly_chart(fig_impact, use_container_width=True)

# ----------------- IMPACTO AMBIENTAL Y CLIMA -----------------
st.header("SYS.02 // ATMOSPHERIC_CORRELATION")

c_a, c_b = st.columns(2)
with c_a:
    st.subheader("PRECIPITATION_VS_DELAY")
    fig_scatter = px.scatter(df, x="precip_mm", y="avg_delay", size="total_flights", 
                           text="index", color_discrete_sequence=['#ffffff'])
    fig_scatter.update_layout(plot_bgcolor='black', paper_bgcolor='black', font=dict(color='white'))
    st.plotly_chart(fig_scatter, use_container_width=True)

with c_b:
    st.subheader("POLLUTION_TELEMETRY (PM2.5)")
    fig_pm = px.line(df, x="index", y="pm25", markers=True, color_discrete_sequence=['#ffffff'])
    fig_pm.update_layout(plot_bgcolor='black', paper_bgcolor='black', font=dict(color='white'))
    st.plotly_chart(fig_pm, use_container_width=True)

st.header("SYS.03 // NODE_DATAFRAME")
st.dataframe(df[["index", "avg_delay", "precip_mm", "visibility_km", "total_flights"]].style.format(precision=2), use_container_width=True)
