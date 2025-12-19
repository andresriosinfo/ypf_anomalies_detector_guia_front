"""
Documentación: Análisis de Variable Individual
Explica cómo construir la página de análisis detallado de una variable desde las tablas SQL
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Análisis Variable Individual - Documentación",
    page_icon="",
    layout="wide"
)

st.title("Análisis de Variable Individual")
st.markdown("---")

# Mostrar el elemento visual tal como aparece en la página de análisis
st.markdown("### Ejemplo Visual")
st.markdown("Así aparece la página de análisis de variable individual:")

# Crear datos de ejemplo para mostrar visualizaciones
dates = pd.date_range(start='2025-01-15 00:00:00', periods=144, freq='10min')
df_ejemplo = pd.DataFrame({
    'ds': dates,
    'y': np.random.normal(100, 8, 144),
    'yhat': np.random.normal(100, 6, 144),
    'yhat_lower': np.random.normal(90, 6, 144),
    'yhat_upper': np.random.normal(110, 6, 144),
    'residual': np.random.normal(0, 3, 144),
    'is_anomaly': np.random.choice([0, 1], size=144, p=[0.92, 0.08]),
    'anomaly_score': np.random.uniform(0, 100, 144),
    'prediction_error_pct': np.random.uniform(0, 15, 144)
})
df_ejemplo['ds'] = pd.to_datetime(df_ejemplo['ds'])

# Mostrar ejemplo de métricas
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Valor Promedio", f"{df_ejemplo['y'].mean():.2f}")
with col2:
    st.metric("Desviación Estándar", f"{df_ejemplo['y'].std():.2f}")
with col3:
    n_anomalias = df_ejemplo['is_anomaly'].sum()
    tasa = (n_anomalias / len(df_ejemplo) * 100)
    st.metric("Anomalías Detectadas", f"{n_anomalias} ({tasa:.1f}%)")
with col4:
    st.metric("Score Promedio", f"{df_ejemplo['anomaly_score'].mean():.1f}")

st.markdown("---")

# Mostrar ejemplo de gráfico de serie temporal detallada
st.markdown("#### Serie Temporal Detallada (Ejemplo)")
fig = make_subplots(
    rows=4, cols=1,
    subplot_titles=('Valor Real vs Predicho', 'Residuales', 'Anomaly Score', 'Error de Predicción (%)'),
    vertical_spacing=0.08,
    row_heights=[0.4, 0.2, 0.2, 0.2]
)

# Subplot 1: Valor Real vs Predicho
fig.add_trace(go.Scatter(x=df_ejemplo['ds'], y=df_ejemplo['yhat_upper'], mode='lines', name='Límite Superior', line=dict(color='rgba(200,200,200,0.5)', width=1, dash='dash'), showlegend=False), row=1, col=1)
fig.add_trace(go.Scatter(x=df_ejemplo['ds'], y=df_ejemplo['yhat_lower'], mode='lines', name='Límite Inferior', line=dict(color='rgba(200,200,200,0.5)', width=1, dash='dash'), fill='tonexty', fillcolor='rgba(200,200,200,0.2)', showlegend=False), row=1, col=1)
fig.add_trace(go.Scatter(x=df_ejemplo['ds'], y=df_ejemplo['yhat'], mode='lines', name='Predicción', line=dict(color='#808080', width=2, dash='dot')), row=1, col=1)
fig.add_trace(go.Scatter(x=df_ejemplo['ds'], y=df_ejemplo['y'], mode='lines', name='Valor Real', line=dict(color='#87CEEB', width=2)), row=1, col=1)

# Subplot 2: Residuales
fig.add_trace(go.Scatter(x=df_ejemplo['ds'], y=df_ejemplo['residual'], mode='lines', name='Residual', line=dict(color='#4A90E2', width=1.5)), row=2, col=1)
fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5, row=2, col=1)

# Subplot 3: Anomaly Score
fig.add_trace(go.Scatter(x=df_ejemplo['ds'], y=df_ejemplo['anomaly_score'], mode='lines+markers', name='Score', line=dict(color='#FFA500', width=2), marker=dict(size=4)), row=3, col=1)

# Subplot 4: Error de Predicción
fig.add_trace(go.Scatter(x=df_ejemplo['ds'], y=df_ejemplo['prediction_error_pct'], mode='lines', name='Error %', line=dict(color='#9B59B6', width=1.5)), row=4, col=1)

fig.update_xaxes(title_text="Tiempo", row=4, col=1)
fig.update_yaxes(title_text="Valor", row=1, col=1)
fig.update_yaxes(title_text="Residual", row=2, col=1)
fig.update_yaxes(title_text="Score", row=3, col=1)
fig.update_yaxes(title_text="Error %", row=4, col=1)

fig.update_layout(height=700, template='plotly_white', hovermode='x unified', showlegend=True)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

st.markdown("""
## Descripción de la Visualización

La **Página de Análisis de Variable Individual** proporciona un análisis detallado y profundo del comportamiento 
de una sola variable de proceso. Incluye múltiples visualizaciones y métricas para entender completamente 
el patrón de la variable y sus anomalías.

### Componentes Principales:

1. **Métricas Resumen** - Tarjetas con estadísticas clave (promedio, desviación estándar, anomalías, score)
2. **Serie Temporal Detallada** - Gráfico multi-panel con 4 subplots:
   - Valor Real vs Predicho con intervalo de confianza
   - Residuales a lo largo del tiempo
   - Anomaly Score a lo largo del tiempo
   - Error de Predicción porcentual
3. **Análisis de Distribución** - Histogramas de valores reales y residuales
4. **Estadísticas Descriptivas** - Tablas con estadísticas detalladas
5. **Patrones de Anomalías** - Análisis temporal de cuándo ocurren las anomalías
6. **Tabla de Anomalías** - Lista detallada de todas las anomalías detectadas

### Características:
- Análisis completo de una variable específica
- Múltiples perspectivas de los mismos datos
- Visualizaciones interactivas
- Período de análisis configurable
""")

st.markdown("---")

st.markdown("## Datos Necesarios")

st.markdown("""
### Tabla: `anomalies_detector`

**Columnas requeridas:**
- `ds` - Fecha y hora (DATETIME)
- `variable` - Nombre de la variable (VARCHAR)
- `y` - Valor real observado (DECIMAL)
- `yhat` - Valor predicho (DECIMAL)
- `yhat_lower` - Límite inferior (DECIMAL)
- `yhat_upper` - Límite superior (DECIMAL)
- `residual` - Diferencia entre real y predicho (DECIMAL)
- `is_anomaly` - Indicador de anomalía (BIT)
- `anomaly_score` - Score de anomalía (DECIMAL)
- `prediction_error_pct` - Error porcentual (DECIMAL)
- `outside_interval` - Fuera del intervalo (BIT) - opcional
- `high_residual` - Residual alto (BIT) - opcional
""")

st.markdown("---")

st.markdown("## Consultas SQL")

st.markdown("""
### 1. Obtener Todos los Datos de una Variable (Período Configurable)

```sql
DECLARE @variable VARCHAR(100) = 'ARO_FC103';
DECLARE @horas INT = 24;
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector WHERE variable = @variable);
DECLARE @cutoff DATETIME;
SET @cutoff = DATEADD(HOUR, -@horas, @ultimo_ts);

SELECT 
    ds,
    y,
    yhat,
    yhat_lower,
    yhat_upper,
    residual,
    is_anomaly,
    anomaly_score,
    prediction_error_pct,
    outside_interval,
    high_residual
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff
ORDER BY ds ASC;
```

### 2. Calcular Métricas Resumen de una Variable

```sql
DECLARE @variable VARCHAR(100) = 'ARO_FC103';
DECLARE @horas INT = 24;
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector WHERE variable = @variable);
DECLARE @cutoff DATETIME;
SET @cutoff = DATEADD(HOUR, -@horas, @ultimo_ts);

SELECT 
    AVG(y) as valor_promedio,
    STDEV(y) as desviacion_estandar,
    MIN(y) as valor_minimo,
    MAX(y) as valor_maximo,
    SUM(CASE WHEN is_anomaly = 1 THEN 1 ELSE 0 END) as n_anomalias,
    COUNT(*) as total_puntos,
    CASE 
        WHEN COUNT(*) > 0 
        THEN SUM(CASE WHEN is_anomaly = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) 
        ELSE 0 
    END as tasa_anomalias,
    AVG(anomaly_score) as score_promedio,
    MAX(anomaly_score) as score_maximo,
    AVG(residual) as residual_promedio,
    STDEV(residual) as residual_desviacion
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff;
```

### 3. Obtener Estadísticas Descriptivas Detalladas

```sql
DECLARE @variable VARCHAR(100) = 'ARO_FC103';
DECLARE @horas INT = 24;
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector WHERE variable = @variable);
DECLARE @cutoff DATETIME;
SET @cutoff = DATEADD(HOUR, -@horas, @ultimo_ts);

-- Estadísticas de valores reales
SELECT 
    'Valores Reales' as tipo,
    COUNT(*) as count,
    AVG(y) as mean,
    STDEV(y) as std,
    MIN(y) as min,
    MAX(y) as max,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY y) OVER () as q25,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY y) OVER () as median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY y) OVER () as q75
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff

UNION ALL

-- Estadísticas de residuales
SELECT 
    'Residuales' as tipo,
    COUNT(*) as count,
    AVG(residual) as mean,
    STDEV(residual) as std,
    MIN(residual) as min,
    MAX(residual) as max,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY residual) OVER () as q25,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY residual) OVER () as median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY residual) OVER () as q75
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff;
```

### 4. Obtener Patrones de Anomalías (Por Hora y Día)

```sql
DECLARE @variable VARCHAR(100) = 'ARO_FC103';
DECLARE @horas INT = 168;  -- 7 días para patrones
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector WHERE variable = @variable);
DECLARE @cutoff DATETIME;
SET @cutoff = DATEADD(HOUR, -@horas, @ultimo_ts);

-- Anomalías por hora del día
SELECT 
    DATEPART(HOUR, ds) as hora,
    COUNT(*) as n_anomalias,
    AVG(anomaly_score) as score_promedio
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff
    AND is_anomaly = 1
GROUP BY DATEPART(HOUR, ds)
ORDER BY hora;

-- Anomalías por día de la semana
SELECT 
    DATENAME(WEEKDAY, ds) as dia_semana,
    COUNT(*) as n_anomalias,
    AVG(anomaly_score) as score_promedio
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff
    AND is_anomaly = 1
GROUP BY DATENAME(WEEKDAY, ds), DATEPART(WEEKDAY, ds)
ORDER BY DATEPART(WEEKDAY, ds);
```

### 5. Obtener Distribución de Scores de Anomalías

```sql
DECLARE @variable VARCHAR(100) = 'ARO_FC103';
DECLARE @horas INT = 24;
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector WHERE variable = @variable);
DECLARE @cutoff DATETIME;
SET @cutoff = DATEADD(HOUR, -@horas, @ultimo_ts);

SELECT 
    CASE 
        WHEN anomaly_score < 50 THEN 'Bajo (0-50)'
        WHEN anomaly_score < 75 THEN 'Medio (50-75)'
        ELSE 'Alto (75-100)'
    END as categoria_score,
    COUNT(*) as frecuencia
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff
    AND is_anomaly = 1
GROUP BY 
    CASE 
        WHEN anomaly_score < 50 THEN 'Bajo (0-50)'
        WHEN anomaly_score < 75 THEN 'Medio (50-75)'
        ELSE 'Alto (75-100)'
    END;
```
""")

st.markdown("---")

st.markdown("""
## Implementación Front-End

### Estructura de Datos

El backend debe retornar múltiples endpoints o un endpoint con estructura compleja:

**Endpoint 1: Datos de Serie Temporal**
```json
{
    "variable": "ARO_FC103",
    "periodo_horas": 24,
    "datos": [
        {
            "ds": "2025-01-15T00:00:00",
            "y": 102.5,
            "yhat": 100.2,
            "yhat_lower": 95.0,
            "yhat_upper": 105.4,
            "residual": 2.3,
            "is_anomaly": 0,
            "anomaly_score": 25.3,
            "prediction_error_pct": 2.3
        },
        ...
    ]
}
```

**Endpoint 2: Métricas Resumen**
```json
{
    "variable": "ARO_FC103",
    "valor_promedio": 100.5,
    "desviacion_estandar": 8.2,
    "n_anomalias": 12,
    "tasa_anomalias": 8.3,
    "score_promedio": 65.2
}
```

**Endpoint 3: Estadísticas Descriptivas**
```json
{
    "valores_reales": {
        "count": 144,
        "mean": 100.5,
        "std": 8.2,
        "min": 85.0,
        "max": 120.0,
        "q25": 95.0,
        "median": 100.0,
        "q75": 105.0
    },
    "residuales": {
        "count": 144,
        "mean": 0.1,
        "std": 3.2,
        ...
    }
}
```

### Lógica de Renderizado

1. **Métricas Resumen:**
   - Crear 4 tarjetas con las métricas principales
   - Formatear números según el tipo (promedio con 2 decimales, porcentajes, etc.)
   - Usar layout de grid de 4 columnas

2. **Serie Temporal Detallada:**
   - Crear gráfico multi-panel con 4 subplots
   - Subplot 1: Valor real vs predicho con intervalo de confianza
   - Subplot 2: Residuales con línea en cero
   - Subplot 3: Anomaly Score con marcadores
   - Subplot 4: Error de predicción porcentual
   - Sincronizar ejes X para comparación temporal

3. **Análisis de Distribución:**
   - Crear dos histogramas lado a lado
   - Histograma de valores reales
   - Histograma de residuales
   - Usar bins apropiados (30 bins recomendado)

4. **Estadísticas Descriptivas:**
   - Mostrar dos tablas con estadísticas
   - Formatear números consistentemente
   - Usar componente de tabla del framework UI

5. **Patrones de Anomalías:**
   - Gráfico de barras por hora del día
   - Gráfico de barras por día de la semana
   - Histograma de distribución de scores
   - Gráfico de pie por tipo de anomalía

6. **Tabla de Anomalías:**
   - Mostrar todas las anomalías detectadas
   - Formatear fechas y números
   - Habilitar ordenamiento y filtros

### Consideraciones de Rendimiento

- Cargar datos de forma lazy (solo cuando se selecciona la variable)
- Cachear datos procesados en el cliente
- Implementar paginación para tablas grandes
- Usar virtualización para gráficos con muchos puntos
- Considerar agregación para períodos muy largos
""")

st.markdown("---")

st.markdown("""
## Consideraciones Adicionales

- La página debe ser completamente responsiva
- Permitir cambio de período de análisis dinámicamente
- Implementar actualización automática para datos en tiempo real
- Mostrar loading states durante la carga de datos
- Manejar casos donde no hay datos o no hay anomalías
- Permitir exportación de datos y gráficos
- Considerar compartir enlace directo a análisis de variable específica
""")
