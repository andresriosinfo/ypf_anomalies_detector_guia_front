"""
Página de Análisis de Variable Individual
Análisis detallado del comportamiento de una sola variable con visualizaciones avanzadas
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# CSS personalizado
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Nunito', -apple-system, BlinkMacSystemFont,
                     "Segoe UI", Helvetica, Arial, sans-serif;
        color: #333333;
    }
    
    h1, h2, h3 {
        font-weight: 600;
        letter-spacing: 0.02em;
        color: #2E9A42;
    }
    </style>
""", unsafe_allow_html=True)


def load_anomalies_data():
    """Carga los datos de anomalías detectadas."""
    try:
        from pathlib import Path
        import glob
        
        # Buscar archivos de anomalías
        for pattern in [
            'pipeline/results/anomalies_detected_*.csv',
            'results/anomalies_detected_*.csv',
            'anomalies_detected*.csv'
        ]:
            files = glob.glob(pattern)
            if files:
                latest_file = max(files, key=lambda x: Path(x).stat().st_mtime)
                df = pd.read_csv(latest_file)
                break
        else:
            df = None
        
        if df is None:
            st.warning("No se encontró archivo de anomalías. Usando datos de ejemplo.")
            dates = pd.date_range(start='2025-01-01', periods=1000, freq='10min')
            variables = ['ARO_FC103', 'ARO_LC101', 'ARO_PC101', 'ARO_TC105']
            df = pd.DataFrame({
                'ds': np.repeat(dates, len(variables)),
                'variable': np.tile(variables, len(dates)),
                'y': np.random.normal(100, 10, len(dates) * len(variables)),
                'yhat': np.random.normal(100, 8, len(dates) * len(variables)),
                'yhat_lower': np.random.normal(95, 8, len(dates) * len(variables)),
                'yhat_upper': np.random.normal(105, 8, len(dates) * len(variables)),
                'residual': np.random.normal(0, 2, len(dates) * len(variables)),
                'is_anomaly': np.random.choice([0, 1], size=len(dates) * len(variables), p=[0.95, 0.05]),
                'anomaly_score': np.random.uniform(0, 100, len(dates) * len(variables)),
                'prediction_error_pct': np.random.uniform(0, 10, len(dates) * len(variables))
            })
            df['outside_interval'] = (df['y'] < df['yhat_lower']) | (df['y'] > df['yhat_upper'])
            df['high_residual'] = np.abs(df['residual']) > 3
            df['is_anomaly'] = (df['outside_interval'] | df['high_residual']).astype(int)
        
        df['ds'] = pd.to_datetime(df['ds'])
        df = df.sort_values(['variable', 'ds']).reset_index(drop=True)
        return df
    except Exception as e:
        st.error(f"Error cargando datos: {e}")
        return None


def plot_detailed_timeseries(df_var, horas=24):
    """Gráfico detallado de serie temporal con múltiples métricas."""
    fig = make_subplots(
        rows=4, cols=1,
        subplot_titles=('Valor Real vs Predicho', 'Residuales', 'Anomaly Score', 'Error de Predicción (%)'),
        vertical_spacing=0.08,
        row_heights=[0.4, 0.2, 0.2, 0.2]
    )
    
    # 1. Valor Real vs Predicho
    fig.add_trace(
        go.Scatter(x=df_var['ds'], y=df_var['yhat_upper'], 
                  mode='lines', name='Límite Superior',
                  line=dict(color='rgba(200,200,200,0.5)', width=1, dash='dash'),
                  showlegend=False),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df_var['ds'], y=df_var['yhat_lower'], 
                  mode='lines', name='Límite Inferior',
                  line=dict(color='rgba(200,200,200,0.5)', width=1, dash='dash'),
                  fill='tonexty', fillcolor='rgba(200,200,200,0.2)',
                  showlegend=False),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df_var['ds'], y=df_var['yhat'], 
                  mode='lines', name='Predicción (yhat)',
                  line=dict(color='#808080', width=2, dash='dot')),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df_var['ds'], y=df_var['y'], 
                  mode='lines', name='Valor Real',
                  line=dict(color='#87CEEB', width=2)),
        row=1, col=1
    )
    
    # Anomalías
    anomalias = df_var[df_var['is_anomaly'] == 1]
    if len(anomalias) > 0:
        fig.add_trace(
            go.Scatter(x=anomalias['ds'], y=anomalias['y'],
                      mode='markers', name='Anomalía',
                      marker=dict(color='#FF6B6B', size=8, symbol='diamond')),
            row=1, col=1
        )
    
    # 2. Residuales
    fig.add_trace(
        go.Scatter(x=df_var['ds'], y=df_var['residual'],
                  mode='lines', name='Residual',
                  line=dict(color='#4A90E2', width=1.5)),
        row=2, col=1
    )
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5, row=2, col=1)
    
    # 3. Anomaly Score
    fig.add_trace(
        go.Scatter(x=df_var['ds'], y=df_var['anomaly_score'],
                  mode='lines+markers', name='Anomaly Score',
                  line=dict(color='#FFA500', width=2),
                  marker=dict(size=4)),
        row=3, col=1
    )
    
    # 4. Error de Predicción
    fig.add_trace(
        go.Scatter(x=df_var['ds'], y=df_var['prediction_error_pct'],
                  mode='lines', name='Error %',
                  line=dict(color='#9B59B6', width=1.5)),
        row=4, col=1
    )
    
    fig.update_xaxes(title_text="Tiempo", row=4, col=1)
    fig.update_yaxes(title_text="Valor", row=1, col=1)
    fig.update_yaxes(title_text="Residual", row=2, col=1)
    fig.update_yaxes(title_text="Score", row=3, col=1)
    fig.update_yaxes(title_text="Error %", row=4, col=1)
    
    fig.update_layout(
        height=900,
        template='plotly_white',
        hovermode='x unified',
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig


def plot_distribution_analysis(df_var):
    """Análisis de distribución de valores."""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Distribución de Valores Reales', 'Distribución de Residuales'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Histograma de valores reales
    fig.add_trace(
        go.Histogram(x=df_var['y'], nbinsx=30, name='Valores Reales',
                    marker_color='#87CEEB', opacity=0.7),
        row=1, col=1
    )
    
    # Histograma de residuales
    fig.add_trace(
        go.Histogram(x=df_var['residual'], nbinsx=30, name='Residuales',
                    marker_color='#4A90E2', opacity=0.7),
        row=1, col=2
    )
    
    fig.update_xaxes(title_text="Valor", row=1, col=1)
    fig.update_xaxes(title_text="Residual", row=1, col=2)
    fig.update_yaxes(title_text="Frecuencia", row=1, col=1)
    fig.update_yaxes(title_text="Frecuencia", row=1, col=2)
    
    fig.update_layout(
        height=400,
        template='plotly_white',
        showlegend=False
    )
    
    return fig


def plot_anomaly_patterns(df_var):
    """Análisis de patrones de anomalías."""
    anomalias = df_var[df_var['is_anomaly'] == 1].copy()
    
    if len(anomalias) == 0:
        return None
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Anomalías por Hora del Día', 'Anomalías por Día de la Semana',
                       'Distribución de Scores', 'Anomalías por Tipo'),
        specs=[[{"type": "bar"}, {"type": "bar"}],
               [{"type": "histogram"}, {"type": "pie"}]]
    )
    
    # Anomalías por hora
    anomalias['hora'] = anomalias['ds'].dt.hour
    horas_count = anomalias['hora'].value_counts().sort_index()
    fig.add_trace(
        go.Bar(x=horas_count.index, y=horas_count.values,
              marker_color='#FF6B6B', name='Anomalías'),
        row=1, col=1
    )
    
    # Anomalías por día de la semana
    anomalias['dia_semana'] = anomalias['ds'].dt.day_name()
    dias_count = anomalias['dia_semana'].value_counts()
    orden_dias = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    dias_count = dias_count.reindex([d for d in orden_dias if d in dias_count.index])
    fig.add_trace(
        go.Bar(x=dias_count.index, y=dias_count.values,
              marker_color='#FFA500', name='Anomalías'),
        row=1, col=2
    )
    
    # Distribución de scores
    fig.add_trace(
        go.Histogram(x=anomalias['anomaly_score'], nbinsx=20,
                    marker_color='#9B59B6', opacity=0.7, name='Score'),
        row=2, col=1
    )
    
    # Anomalías por tipo
    tipo_counts = {
        'Fuera de Intervalo': anomalias['outside_interval'].sum() if 'outside_interval' in anomalias.columns else 0,
        'Residual Alto': anomalias['high_residual'].sum() if 'high_residual' in anomalias.columns else 0
    }
    fig.add_trace(
        go.Pie(labels=list(tipo_counts.keys()), values=list(tipo_counts.values()),
              marker_colors=['#DC143C', '#FF8C00']),
        row=2, col=2
    )
    
    fig.update_xaxes(title_text="Hora", row=1, col=1)
    fig.update_xaxes(title_text="Día", row=1, col=2)
    fig.update_xaxes(title_text="Score", row=2, col=1)
    fig.update_yaxes(title_text="Cantidad", row=1, col=1)
    fig.update_yaxes(title_text="Cantidad", row=1, col=2)
    fig.update_yaxes(title_text="Frecuencia", row=2, col=1)
    
    fig.update_layout(
        height=700,
        template='plotly_white',
        showlegend=False
    )
    
    return fig


def main():
    """Función principal de la página."""
    
    # Cargar datos
    df = load_anomalies_data()
    if df is None:
        st.error("No se pudieron cargar los datos")
        st.stop()
    
    st.title("Análisis de Variable Individual")
    st.markdown("Análisis detallado del comportamiento de una variable de proceso")
    st.markdown("---")
    
    # Sidebar para selección
    with st.sidebar:
        st.markdown("### Selección de Variable")
        
        variables = sorted(df['variable'].unique()) if 'variable' in df.columns else []
        if len(variables) == 0:
            st.error("No hay variables disponibles")
            st.stop()
        
        variable_selected = st.selectbox(
            "Variable a analizar",
            options=variables,
            index=0
        )
        
        horas_analisis = st.slider(
            "Período de análisis (horas)",
            min_value=1,
            max_value=168,  # 7 días
            value=24,
            step=1
        )
        
        mostrar_anomalias = st.checkbox("Resaltar anomalías", value=True)
    
    # Filtrar datos de la variable seleccionada
    df_var = df[df['variable'] == variable_selected].copy()
    
    if len(df_var) == 0:
        st.error(f"No hay datos para la variable {variable_selected}")
        st.stop()
    
    # Filtrar por período
    ultimo_ts = df_var['ds'].max()
    cutoff = ultimo_ts - timedelta(hours=horas_analisis)
    df_var = df_var[df_var['ds'] >= cutoff].sort_values('ds').reset_index(drop=True)
    
    # Métricas resumen
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Valor Promedio", f"{df_var['y'].mean():.2f}")
    with col2:
        st.metric("Desviación Estándar", f"{df_var['y'].std():.2f}")
    with col3:
        n_anomalias = df_var['is_anomaly'].sum()
        tasa = (n_anomalias / len(df_var) * 100) if len(df_var) > 0 else 0
        st.metric("Anomalías Detectadas", f"{n_anomalias} ({tasa:.1f}%)")
    with col4:
        st.metric("Score Promedio", f"{df_var['anomaly_score'].mean():.1f}")
    
    st.markdown("---")
    
    # Gráfico principal: Serie temporal detallada
    st.markdown("## Serie Temporal Detallada")
    st.markdown(f"Análisis de {variable_selected} en las últimas {horas_analisis} horas")
    
    fig_timeseries = plot_detailed_timeseries(df_var, horas_analisis)
    st.plotly_chart(fig_timeseries, use_container_width=True)
    
    st.markdown("---")
    
    # Análisis de distribución
    st.markdown("## Análisis de Distribución")
    
    fig_dist = plot_distribution_analysis(df_var)
    st.plotly_chart(fig_dist, use_container_width=True)
    
    # Estadísticas descriptivas
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Estadísticas de Valores Reales")
        stats_real = df_var['y'].describe()
        st.dataframe(stats_real, use_container_width=True)
    
    with col2:
        st.markdown("### Estadísticas de Residuales")
        stats_residual = df_var['residual'].describe()
        st.dataframe(stats_residual, use_container_width=True)
    
    st.markdown("---")
    
    # Análisis de patrones de anomalías
    if n_anomalias > 0:
        st.markdown("## Patrones de Anomalías")
        
        fig_patterns = plot_anomaly_patterns(df_var)
        if fig_patterns:
            st.plotly_chart(fig_patterns, use_container_width=True)
        
        # Tabla de anomalías
        st.markdown("### Detalle de Anomalías")
        anomalias_display = df_var[df_var['is_anomaly'] == 1][
            ['ds', 'y', 'yhat', 'anomaly_score', 'prediction_error_pct', 'residual']
        ].copy()
        anomalias_display['ds'] = anomalias_display['ds'].dt.strftime('%Y-%m-%d %H:%M:%S')
        anomalias_display = anomalias_display.round(2)
        st.dataframe(anomalias_display, use_container_width=True, hide_index=True)
    else:
        st.info("No se detectaron anomalías en el período seleccionado")
    
    st.markdown("---")
    
    # Footer
    st.markdown("""
    <div style='text-align: center; color: #666666; padding: 1rem; font-size: 0.85rem;'>
        Análisis de Variable Individual - Sistema de Detección de Anomalías
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
