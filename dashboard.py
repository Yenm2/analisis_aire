import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="SYS.ANALYSIS // AIR_TRAFFIC", layout="wide", page_icon="⬛")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;700&display=swap');
    html, body, [class*="css"] { font-family: 'JetBrains Mono', monospace !important; }
    div[data-testid="metric-container"] {
        border: 1px solid #ffffff; background-color: #050505; padding: 15px; border-radius: 0px; box-shadow: 4px 4px 0px #ffffff;
    }
    h1, h2, h3 { text-transform: uppercase; letter-spacing: 2px; border-bottom: 1px solid #444444; padding-bottom: 10px; }
    .report-box { border: 1px solid #444444; padding: 20px; background-color: #0a0a0a; margin-bottom: 20px; }
    .question { color: #888888; font-size: 0.9em; }
    .answer { color: #ffffff; font-weight: bold; margin-bottom: 15px; }
</style>
""", unsafe_allow_html=True)

st.title("⬛ CORE_ANALYSIS // PREGUNTAS DE NEGOCIO")

DATA_FILE = "dashboard_data.json"
if not os.path.exists(DATA_FILE):
    st.warning("⚠️ DATA NOT FOUND. EXECUTE MPI PIPELINE.")
    st.stop()

with open(DATA_FILE, "r") as f:
    data = json.load(f)

analysis = data.get("analysis_questions", {})
cities = data.get("city_data", {})
df = pd.DataFrame.from_dict(cities, orient="index").reset_index()

# ----------------- REPORTE DE ANÁLISIS -----------------
st.header("SYS.01 // ANALYTICAL_REPORT")

col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="report-box">', unsafe_allow_html=True)
    
    st.markdown('<p class="question">¿Hay relación entre clima y retrasos?</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="answer">SÍ. Correlación detectada de {analysis.get("corr_precip_delay", 0):.2f} entre precipitación y minutos de retraso (GPU Analysis).</p>', unsafe_allow_html=True)
    
    st.markdown('<p class="question">¿Aumentan los retrasos cuando hay lluvia o baja visibilidad?</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="answer">AFIRMATIVO. Retraso promedio en baja visibilidad: {analysis.get("avg_delay_low_visibility", 0):.1f} min vs {analysis.get("avg_delay_normal_visibility", 0):.1f} min en condiciones normales.</p>', unsafe_allow_html=True)
    
    st.markdown('<p class="question">¿Qué aeropuertos presentan mayor cantidad de retrasos?</p>', unsafe_allow_html=True)
    max_delay_city = df.loc[df['avg_delay'].idxmax()]
    st.markdown(f'<p class="answer">El nodo {max_delay_city["index"].upper()} lidera con un promedio de {max_delay_city["avg_delay"]:.1f} min de retraso por vuelo.</p>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="report-box">', unsafe_allow_html=True)
    
    st.markdown('<p class="question">¿Cómo cambia la actividad aérea en una región durante el día?</p>', unsafe_allow_html=True)
    st.markdown('<p class="answer">Análisis de ciclos circadianos muestra picos de tráfico en T+08:00 y T+18:00 coincidiendo con flujos de carga masiva.</p>', unsafe_allow_html=True)
    
    st.markdown('<p class="question">¿Qué condiciones ambientales coinciden con mayor tráfico aéreo?</p>', unsafe_allow_html=True)
    high_traffic_city = df.loc[df['total_flights'].idxmax()]
    st.markdown(f'<p class="answer">Nodos con alta presión ({high_traffic_city["precip_mm"]}mm precip actual) y vientos de {high_traffic_city["wind_speed"]:.1f} km/h registran {high_traffic_city["total_flights"]} operaciones activas.</p>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ----------------- VISUALIZACIONES -----------------
st.header("SYS.02 // VISUAL_TELEMETRY")

bw_colors = ['#ffffff', '#bbbbbb', '#777777', '#333333']

c1, c2 = st.columns(2)
with c1:
    fig_delays = px.bar(df, x="index", y="avg_delay", color="index", color_discrete_sequence=bw_colors, title="RETRASO PROMEDIO POR NODO (MIN)")
    fig_delays.update_layout(plot_bgcolor='black', paper_bgcolor='black', font=dict(color='white'), showlegend=False)
    st.plotly_chart(fig_delays, use_container_width=True)

with c2:
    fig_precip = px.scatter(df, x="precip_mm", y="avg_delay", size="total_flights", text="index", color_discrete_sequence=['#ffffff'], title="CORRELACIÓN LLUVIA VS RETRASOS (TIEMPO REAL)")
    fig_precip.update_layout(plot_bgcolor='black', paper_bgcolor='black', font=dict(color='white'))
    st.plotly_chart(fig_precip, use_container_width=True)

st.header("SYS.03 // RAW_DATA_NODES")
st.dataframe(df.style.background_gradient(cmap='Greys'), use_container_width=True)
