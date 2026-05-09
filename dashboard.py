import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
import os

# Configuración de página
st.set_page_config(page_title="SYS.MONITOR // AIR_TRAFFIC", layout="wide", page_icon="⬛")

# CSS para estilo minimalista futurista B/N
st.markdown("""
<style>
    /* Tipografía monoespaciada para aspecto terminal/futurista */
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'JetBrains Mono', monospace !important;
    }
    
    /* Contenedores de métricas con bordes definidos estilo Cyberpunk/Minimalista */
    div[data-testid="metric-container"] {
        border: 1px solid #ffffff;
        background-color: #050505;
        padding: 15px;
        border-radius: 0px; /* Cero redondeo, ángulos rectos */
        box-shadow: 4px 4px 0px #ffffff; /* Sombra dura asimétrica */
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    div[data-testid="metric-container"]:hover {
        transform: translate(2px, 2px);
        box-shadow: 2px 2px 0px #ffffff;
    }
    
    /* Líneas separadoras y Headers */
    h1, h2, h3 {
        text-transform: uppercase;
        letter-spacing: 2px;
        border-bottom: 1px solid #444444;
        padding-bottom: 10px;
    }
    
    /* Estilizar mensajes de alerta sin colores vibrantes */
    div[data-testid="stAlert"] {
        border-radius: 0;
        border: 1px solid #ffffff;
        background-color: transparent !important;
        color: #ffffff;
    }
    
    /* Ocultar menú de streamlit para inmersión */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

st.title("⬛ CORE_MONITOR // ATMOSPHERE & TRAFFIC")
st.markdown("> **SYS_STATUS:** LIVE COMPARATIVE ANALYSIS [CUU, CDMX, MTY, GDL] // PARALLEL PROCESSING // GPU_ACTV")

# Cargar datos
DATA_FILE = "dashboard_data.json"
if not os.path.exists(DATA_FILE):
    st.warning("⚠️ DATA NOT FOUND. EXECUTE MPI PIPELINE FIRST.")
    st.stop()

with open(DATA_FILE, "r") as f:
    data = json.load(f)

gpu_data = data.get("gpu_analysis", {})
rt_data = data.get("realtime_comparison", {})

df = pd.DataFrame.from_dict(rt_data, orient="index").reset_index()
df.rename(columns={"index": "Ciudad"}, inplace=True)

# Paleta estricta Blanco, Gris y Negro
bw_colors = ['#ffffff', '#bbbbbb', '#777777', '#333333']

# ----------------- ALERTAS Y GPU -----------------
st.header("SYS.01 // GPU_COMPUTE_METRICS")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("RECORDS_PROCESSED", f"{gpu_data.get('historico_records', 0):,}")
with col2:
    st.metric("ANOMALIES_DETECTED", f"{gpu_data.get('anomalias_detectadas', 0):,}")
with col3:
    st.metric("CORRELATION_COEF", f"{gpu_data.get('correlacion_altitud_pm25', 0):.4f}")

st.markdown("<br>", unsafe_allow_html=True)

# ----------------- COMPARATIVA EN TIEMPO REAL -----------------
st.header("SYS.02 // REALTIME_NODES_STATUS")

max_risk_city = df.loc[df['environmental_risk_index'].idxmax()]

if max_risk_city['environmental_risk_index'] > 2.0:
    st.warning(f"/// ALERTA_CRÍTICA: ALTO RIESGO EN NODO [{max_risk_city['Ciudad'].upper()}]. VISIBILIDAD COMPROMETIDA ///")
else:
    st.info(f"/// SISTEMA NOMINAL: TODOS LOS NODOS DENTRO DE PARÁMETROS ACEPTABLES ///")

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("ENVIRONMENTAL_RISK")
    fig_risk = px.bar(df, x="Ciudad", y="environmental_risk_index", 
                      color="Ciudad", 
                      color_discrete_sequence=bw_colors,
                      text_auto='.2f')
    fig_risk.update_layout(
        plot_bgcolor='black', paper_bgcolor='black', 
        font=dict(color='white', family='JetBrains Mono'),
        xaxis=dict(showgrid=False, linecolor='white', title=""),
        yaxis=dict(showgrid=True, gridcolor='#333333', linecolor='white', title="RISK_INDEX"),
        showlegend=False,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    st.plotly_chart(fig_risk, use_container_width=True)

with col_b:
    st.subheader("LOW_ALT_FLIGHTS_DIST")
    fig_flights = px.pie(df, names="Ciudad", values="low_altitude_flights",
                         color_discrete_sequence=bw_colors, hole=0.7)
    fig_flights.update_traces(
        textinfo='percent+label', 
        marker=dict(line=dict(color='#000000', width=3)),
        hoverinfo='label+percent'
    )
    fig_flights.update_layout(
        plot_bgcolor='black', paper_bgcolor='black', 
        font=dict(color='white', family='JetBrains Mono'),
        showlegend=False,
        annotations=[dict(text='TRAFFIC', x=0.5, y=0.5, font_size=20, showarrow=False, font=dict(color="white"))],
        margin=dict(l=0, r=0, t=30, b=0)
    )
    st.plotly_chart(fig_flights, use_container_width=True)

# ----------------- DETALLE TABULAR -----------------
st.header("SYS.03 // MULTIDIMENSIONAL_TELEMETRY")

fig_radar = go.Figure()
for i, row in df.iterrows():
    # Cerrar el polígono repitiendo el primer valor
    r_values = [row['pm25'], row['pm10'], row['o3']*1000, row['pm25']]
    theta_values = ['PM2.5', 'PM10', 'O3 (x1000)', 'PM2.5']
    
    fig_radar.add_trace(go.Scatterpolar(
        r=r_values,
        theta=theta_values,
        mode='lines',
        line=dict(color=bw_colors[i], width=2),
        fill='toself',
        fillcolor=f"rgba(255,255,255, {0.1 if i==0 else 0.05})",
        name=row['Ciudad'].upper()
    ))

fig_radar.update_layout(
    polar=dict(
        radialaxis=dict(visible=True, gridcolor='#333333', linecolor='white', tickfont=dict(color='#888888')),
        angularaxis=dict(gridcolor='#333333', linecolor='white', tickfont=dict(color='white', size=14)),
        bgcolor='black'
    ),
    plot_bgcolor='black', paper_bgcolor='black', 
    font=dict(color='white', family='JetBrains Mono'),
    showlegend=True,
    legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="right", x=1),
    margin=dict(l=40, r=40, t=40, b=40)
)

col_t1, col_t2 = st.columns([2, 1])
with col_t1:
    st.plotly_chart(fig_radar, use_container_width=True)
with col_t2:
    st.markdown("<br><br>", unsafe_allow_html=True)
    # Tabla minimalista
    styled_df = df[['Ciudad', 'pm25', 'pm10', 'total_flights']].copy()
    styled_df.columns = ["NODO", "PM2.5", "PM10", "FLIGHTS"]
    st.dataframe(styled_df, use_container_width=True, hide_index=True)
