import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

# 1. CONFIGURACIÓN ESTÉTICA DE LA PÁGINA (Enterprise Level)
st.set_page_config(
    page_title="Aerospace Predictive Analytics Platform",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_FILE = "aerospace_analytics.db"

@st.cache_data(ttl=60)
def load_analytics_data():
    """Conexión optimizada con DuckDB"""
    con = duckdb.connect(DB_FILE)
    query = """
        SELECT 
            flight_id, altitude, airspeed, vibration_g, 
            thermal_gradient, cycles_count, avg_strain, critical_fatiga_target
        FROM mart_predicted_features
    """
    df = con.execute(query).df()
    con.close()
    return df

# 2. ARQUITECTURA DE DISEÑO UI/UX (CSS Inyectado Profesional)
st.markdown("""
    <style>
    /* Fondo general de la plataforma */
    .main { background-color: #f8fafc; }
    
    /* Título principal corporativo */
    h1 { font-family: 'Inter', sans-serif; font-weight: 800; color: #0f172a; letter-spacing: -0.03em; padding-bottom: 0rem; }
    h3 { font-family: 'Inter', sans-serif; font-weight: 600; color: #334155; margin-bottom: 1rem; }
    
    /* Tarjetas de métricas estilizadas */
    div[data-testid="stMetricValue"] { font-size: 2.4rem; font-weight: 700; color: #1e3a8a; letter-spacing: -0.02em; }
    div[data-testid="stMetricLabel"] { font-size: 0.85rem; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; }
    
    /* Contenedores para emular tarjetas físicas (Cards) */
    div.stColumn > div {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px 0 rgba(0, 0, 0, 0.03);
        border: 1px solid #e2e8f0;
    }
    
    /* Líneas divisorias sutiles */
    hr { margin-top: 1.5rem; margin-bottom: 1.5rem; border-color: #cbd5e1; }
    </style>
""", unsafe_allow_html=True)

try:
    raw_df = load_analytics_data()

    # 3. PANEL LATERAL (Filtros de control operativos)
    st.sidebar.header("🎯 Parámetros de Operación")
    st.sidebar.markdown("Regulación de umbrales para pruebas de estrés estructural de la flota.")
    
    lista_vuelos = ["Todos los Vuelos"] + list(raw_df['flight_id'].unique())
    vuelo_seleccionado = st.sidebar.selectbox("Identificador de Vuelo:", lista_vuelos)
    
    vibration_threshold = st.sidebar.slider(
        "Umbral Crítico de Vibración (G):", 
        min_value=0.5, max_value=5.0, value=1.2, step=0.1
    )

    # Filtrado dinámico
    df = raw_df.copy()
    if vuelo_seleccionado != "Todos los Vuelos":
        df = df[df['flight_id'] == vuelo_seleccionado]
        
    df['critical_fatiga_target'] = (df['vibration_g'] > vibration_threshold).astype(int)

    # 4. CABECERA
    st.title("✈️ Aerospace Predictive Analytics Platform")
    st.markdown("<p style='color: #64748b; font-size: 1.1rem; margin-top: -0.5rem;'>Monitoreo analítico de integridad estructural y modelos predictivos de fatiga en tiempo real.</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # 5. BLOQUE DE MÉTRICAS (Estructura de KPIs limpios)
    total_records = len(df)
    alert_records = len(df[df['critical_fatiga_target'] == 1])
    safe_records = total_records - alert_records
    ratio_alerta = (alert_records / total_records * 100) if total_records > 0 else 0
    avg_vib = df['vibration_g'].mean() if total_records > 0 else 0

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    with kpi1:
        st.metric(label="Muestras Telemetría", value=f"{total_records:,}")
    with kpi2:
        st.metric(label="Registros Estables", value=f"{safe_records:,}")
    with kpi3:
        st.metric(
            label="Alertas Críticas", 
            value=f"{alert_records:,}", 
            delta=f"{ratio_alerta:.1f}% tasa", 
            delta_color="inverse" if alert_records > 0 else "normal"
        )
    with kpi4:
        st.metric(label="Vibración Promedio", value=f"{avg_vib:.2f} G")

    st.markdown("<br>", unsafe_allow_html=True)

    # 6. FILA DE GRÁFICOS (Diseño asimétrico premium)
    col_graf1, col_graf2 = st.columns([1, 1.6])
    
    with col_graf1:
        st.subheader("Distribución de Seguridad")
        df_pie = pd.DataFrame({
            'Estado': ['Vuelo Seguro', 'Riesgo de Fatiga'],
            'Cantidad': [safe_records, alert_records]
        })
        fig_pie = px.pie(
            df_pie, values='Cantidad', names='Estado', 
            color='Estado',
            color_discrete_map={'Vuelo Seguro': '#0ea5e9', 'Riesgo de Fatiga': '#f43f5e'},
            hole=0.55
        )
        fig_pie.update_traces(textposition='outside', textinfo='percent')
        fig_pie.update_layout(
            showlegend=True, 
            legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
            margin=dict(t=20, b=20, l=10, r=10), 
            height=300,
            paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with col_graf2:
        st.subheader("Análisis de Dispersión: Esfuerzo Mecánico vs. Vibración")
        fig_scatter = px.scatter(
            df, x='vibration_g', y='avg_strain', 
            color='critical_fatiga_target',
            labels={'vibration_g': 'Vibración (G)', 'avg_strain': 'Deformación (Microstrains)'},
            color_discrete_map={0: '#0ea5e9', 1: '#f43f5e'},
            hover_data=['flight_id', 'altitude']
        )
        fig_scatter.update_layout(
            margin=dict(t=10, b=10, l=10, r=10), 
            height=300,
            showlegend=False,
            plot_bgcolor='rgba(248,250,252,1)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        fig_scatter.update_xaxes(showgrid=True, gridcolor='#e2e8f0', zeroline=False, tickfont=dict(color='#64748b'))
        fig_scatter.update_yaxes(showgrid=True, gridcolor='#e2e8f0', zeroline=False, tickfont=dict(color='#64748b'))
        st.plotly_chart(fig_scatter, use_container_width=True)

    # 7. REGISTRO DE AUDITORÍA (Tabla con formato limpio)
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("📋 Registro de Auditoría de Telemetría (Capa Oro)")
    
    styled_df = df[['flight_id', 'altitude', 'airspeed', 'vibration_g', 'avg_strain', 'critical_fatiga_target']].copy()
    styled_df.columns = ['ID Vuelo', 'Altitud (ft)', 'Velocidad (kts)', 'Vibración (G)', 'Estrés Promedio', 'Código Alerta']
    
    st.dataframe(
        styled_df.sort_values(by='Vibración (G)', ascending=False),
        use_container_width=True,
        hide_index=True
    )

except Exception as e:
    st.error(f"Error crítico en el renderizado del sistema: {e}")