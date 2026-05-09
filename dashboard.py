import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
import os

# Configuración de página
st.set_page_config(page_title="Monitor Atmosférico & Tráfico Aéreo", layout="wide", page_icon="✈️")

st.title("✈️ Sistema de Monitoreo: Tráfico Aéreo y Salud Atmosférica")
st.markdown("Comparativa en tiempo real entre Chihuahua, CDMX, Monterrey y Guadalajara, respaldada por procesamiento paralelo y aceleración GPU.")

# Cargar datos
DATA_FILE = "dashboard_data.json"
if not os.path.exists(DATA_FILE):
    st.warning("⚠️ No se encontró el archivo de datos. Asegúrate de ejecutar primero el pipeline MPI: `mpiexec -n 5 python pipeline_aire.py`")
    st.stop()

with open(DATA_FILE, "r") as f:
    data = json.load(f)

gpu_data = data.get("gpu_analysis", {})
rt_data = data.get("realtime_comparison", {})

df = pd.DataFrame.from_dict(rt_data, orient="index").reset_index()
df.rename(columns={"index": "Ciudad"}, inplace=True)

# ----------------- ALERTAS Y GPU -----------------
st.header("1. Alertas Históricas y Aceleración CUDA")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Registros Procesados (GPU)", f"{gpu_data.get('historico_records', 0):,}")
with col2:
    st.metric("Anomalías Detectadas", f"{gpu_data.get('anomalias_detectadas', 0):,}", delta_color="inverse")
with col3:
    st.metric("Correlación (Altitud vs PM2.5)", f"{gpu_data.get('correlacion_altitud_pm25', 0):.4f}", 
              help="Correlación negativa implica que a menor altitud, mayor PM2.5")

# ----------------- COMPARATIVA EN TIEMPO REAL -----------------
st.header("2. Estado Actual de las Ciudades")

# Identificar ciudad con mayor riesgo
max_risk_city = df.loc[df['environmental_risk_index'].idxmax()]

if max_risk_city['environmental_risk_index'] > 2.0:
    st.error(f"🚨 ALERTA: Alta concentración de contaminantes y densidad de vuelos en **{max_risk_city['Ciudad']}**. Posibles retrasos por baja visibilidad.")
else:
    st.success(f"✅ Condiciones estables en la mayoría de las ciudades.")

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Índice de Riesgo Ambiental por Ciudad")
    fig_risk = px.bar(df, x="Ciudad", y="environmental_risk_index", 
                      color="Ciudad", 
                      title="Salud Atmosférica (Menor es mejor)",
                      text_auto='.2f')
    st.plotly_chart(fig_risk, use_container_width=True)

with col_b:
    st.subheader("Tráfico Aéreo a Baja Altitud (< 3000m)")
    fig_flights = px.pie(df, names="Ciudad", values="low_altitude_flights",
                         title="Distribución de Vuelos Potencialmente Contaminantes")
    st.plotly_chart(fig_flights, use_container_width=True)

# ----------------- DETALLE TABULAR -----------------
st.header("3. Detalle de Contaminantes")

fig_radar = go.Figure()
for i, row in df.iterrows():
    fig_radar.add_trace(go.Scatterpolar(
        r=[row['pm25'], row['pm10'], row['o3']*1000],
        theta=['PM2.5', 'PM10', 'O3 (x1000)'],
        fill='toself',
        name=row['Ciudad']
    ))

fig_radar.update_layout(
    polar=dict(radialaxis=dict(visible=True)),
    showlegend=True,
    title="Comparativa Multidimensional de Contaminantes"
)

col_t1, col_t2 = st.columns([2, 1])
with col_t1:
    st.plotly_chart(fig_radar, use_container_width=True)
with col_t2:
    st.dataframe(df[['Ciudad', 'pm25', 'pm10', 'elevation_m', 'total_flights']].style.highlight_max(axis=0))

