"""
Documentación: Series Temporales de Anomalías
Explica cómo construir los gráficos de series temporales con detección de anomalías desde las tablas SQL
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Series Temporales Anomalías - Documentación",
    page_icon="",
    layout="wide"
)

st.title("Series Temporales de Anomalías")
st.markdown("---")

# Mostrar el elemento visual tal como aparece en app.py
st.markdown("### Ejemplo Visual")
st.markdown("Así aparece el gráfico de serie temporal con anomalías en el dashboard:")

# Crear datos de ejemplo
dates = pd.date_range(start='2025-01-15 13:00:00', periods=60, freq='10min')
df_ejemplo = pd.DataFrame({
    'ds': dates,
    'y': np.random.normal(100, 5, 60),
    'yhat': np.random.normal(100, 4, 60),
    'yhat_lower': np.random.normal(95, 4, 60),
    'yhat_upper': np.random.normal(105, 4, 60),
    'is_anomaly': np.random.choice([0, 1], size=60, p=[0.92, 0.08]),
    'anomaly_score': np.random.uniform(0, 100, 60)
})
df_ejemplo['ds'] = pd.to_datetime(df_ejemplo['ds'])

# Calcular límites simétricos
margen_promedio = ((df_ejemplo['yhat_upper'] - df_ejemplo['yhat']).abs() + 
                   (df_ejemplo['yhat'] - df_ejemplo['yhat_lower']).abs()).mean() / 2
df_ejemplo['yhat_upper_sym'] = df_ejemplo['yhat'] + margen_promedio
df_ejemplo['yhat_lower_sym'] = df_ejemplo['yhat'] - margen_promedio

# Crear gráfico de ejemplo
fig = go.Figure()

# Área sombreada del intervalo de confianza
x_fill = list(df_ejemplo['ds']) + list(df_ejemplo['ds'][::-1])
y_fill = list(df_ejemplo['yhat_upper_sym']) + list(df_ejemplo['yhat_lower_sym'][::-1])
fig.add_trace(go.Scatter(
    x=x_fill,
    y=y_fill,
    fill='toself',
    fillcolor='rgba(200, 200, 200, 0.3)',
    line=dict(width=0),
    name='Intervalo de Confianza (95%)',
    showlegend=True,
    hoverinfo='skip'
))

# Línea de predicción
fig.add_trace(go.Scatter(
    x=df_ejemplo['ds'],
    y=df_ejemplo['yhat'],
    mode='lines',
    name='Valor Predicho (yhat)',
    line=dict(color='#808080', width=3, dash='dot')
))

# Límites
fig.add_trace(go.Scatter(
    x=df_ejemplo['ds'],
    y=df_ejemplo['yhat_upper_sym'],
    mode='lines',
    name='Límite Superior',
    line=dict(color='#B0B0B0', width=1.5, dash='dash'),
    opacity=0.7
))
fig.add_trace(go.Scatter(
    x=df_ejemplo['ds'],
    y=df_ejemplo['yhat_lower_sym'],
    mode='lines',
    name='Límite Inferior',
    line=dict(color='#B0B0B0', width=1.5, dash='dash'),
    opacity=0.7
))

# Valor real
fig.add_trace(go.Scatter(
    x=df_ejemplo['ds'],
    y=df_ejemplo['y'],
    mode='lines',
    name='Valor Real',
    line=dict(color='#87CEEB', width=2)
))

# Anomalías
anomalias = df_ejemplo[df_ejemplo['is_anomaly'] == 1]
if len(anomalias) > 0:
    anomalias_arriba = anomalias[anomalias['y'] > anomalias['yhat_upper_sym']]
    anomalias_abajo = anomalias[anomalias['y'] < anomalias['yhat_lower_sym']]
    
    if len(anomalias_arriba) > 0:
        fig.add_trace(go.Scatter(
            x=anomalias_arriba['ds'],
            y=anomalias_arriba['y'],
            mode='markers',
            name='Anomalía',
            marker=dict(color='#FF6B6B', size=10, symbol='triangle-up')
        ))
    if len(anomalias_abajo) > 0:
        fig.add_trace(go.Scatter(
            x=anomalias_abajo['ds'],
            y=anomalias_abajo['y'],
            mode='markers',
            name='Anomalía',
            marker=dict(color='#FF6B6B', size=10, symbol='triangle-down'),
            showlegend=False
        ))

fig.update_layout(
    title='ARO_FC103 | 5 anomalías (8.3%)',
    xaxis_title='Tiempo',
    yaxis_title='Valor',
    height=450,
    template='plotly_white',
    hovermode='x unified'
)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

st.markdown("""
## Descripción de la Visualización

El **Gráfico de Series Temporales con Anomalías** muestra la evolución temporal de una variable de proceso 
con la detección visual de anomalías. Es el elemento central para entender el comportamiento de las variables.

### Componentes Visuales:

1. **Área Sombreada (Intervalo de Confianza)** - Zona gris que representa el rango esperado de valores
2. **Línea Punteada (yhat)** - Valor predicho por el modelo Prophet
3. **Líneas de Límites** - Límites superior e inferior del intervalo de confianza
4. **Línea Azul (Valor Real)** - Valores reales observados de la variable
5. **Marcadores Rojos (Anomalías)** - Triángulos que indican puntos detectados como anomalías

### Características:
- Visualización interactiva con zoom y pan
- Tooltips al pasar el mouse sobre los puntos
- Leyenda interactiva para mostrar/ocultar series
- Detección visual clara de anomalías fuera del intervalo
""")

st.markdown("---")

st.markdown("## Datos Necesarios")

st.markdown("""
### Tabla: `anomalies_detector`

**Columnas requeridas para el gráfico:**
- `ds` - Fecha y hora (DATETIME)
- `variable` - Nombre de la variable (VARCHAR)
- `y` - Valor real observado (DECIMAL)
- `yhat` - Valor predicho (DECIMAL)
- `yhat_lower` - Límite inferior del intervalo (DECIMAL)
- `yhat_upper` - Límite superior del intervalo (DECIMAL)
- `is_anomaly` - Indicador de anomalía (BIT)
- `anomaly_score` - Score de anomalía (DECIMAL)
""")

st.markdown("---")

st.markdown("## Consultas SQL")

st.markdown("""
### 1. Obtener Datos de Serie Temporal para una Variable (Última Hora)

```sql
DECLARE @variable VARCHAR(100) = 'ARO_FC103';
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector WHERE variable = @variable);
DECLARE @cutoff_1h DATETIME;
SET @cutoff_1h = DATEADD(HOUR, -1, @ultimo_ts);

SELECT 
    ds,
    y,
    yhat,
    yhat_lower,
    yhat_upper,
    is_anomaly,
    anomaly_score,
    residual,
    prediction_error_pct
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff_1h
ORDER BY ds ASC;
```

### 2. Obtener Datos para Múltiples Variables (Variables con Anomalías)

```sql
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector);
DECLARE @cutoff_1h DATETIME;
SET @cutoff_1h = DATEADD(HOUR, -1, @ultimo_ts);

-- Primero obtener variables con anomalías recientes
WITH variables_anomalias AS (
    SELECT DISTINCT variable
    FROM dbo.anomalies_detector
    WHERE ds >= @cutoff_1h
        AND is_anomaly = 1
)
SELECT 
    a.ds,
    a.variable,
    a.y,
    a.yhat,
    a.yhat_lower,
    a.yhat_upper,
    a.is_anomaly,
    a.anomaly_score,
    a.residual,
    a.prediction_error_pct
FROM dbo.anomalies_detector a
INNER JOIN variables_anomalias v ON a.variable = v.variable
WHERE a.ds >= @cutoff_1h
ORDER BY a.variable, a.ds ASC;
```

### 3. Calcular Estadísticas de Anomalías para el Título

```sql
DECLARE @variable VARCHAR(100) = 'ARO_FC103';
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector WHERE variable = @variable);
DECLARE @cutoff_1h DATETIME;
SET @cutoff_1h = DATEADD(HOUR, -1, @ultimo_ts);

SELECT 
    COUNT(*) as total_puntos,
    SUM(CASE WHEN is_anomaly = 1 THEN 1 ELSE 0 END) as n_anomalias,
    CASE 
        WHEN COUNT(*) > 0 
        THEN SUM(CASE WHEN is_anomaly = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) 
        ELSE 0 
    END as tasa_anomalias
FROM dbo.anomalies_detector
WHERE variable = @variable
    AND ds >= @cutoff_1h;
```
""")

st.markdown("---")

st.markdown("""
## Implementación Front-End

### Estructura de Datos

El backend debe retornar un array de objetos con la siguiente estructura:

```json
[
    {
        "ds": "2025-01-15T13:00:00",
        "y": 102.5,
        "yhat": 100.2,
        "yhat_lower": 95.0,
        "yhat_upper": 105.4,
        "is_anomaly": 0,
        "anomaly_score": 25.3,
        "residual": 2.3,
        "prediction_error_pct": 2.3
    },
    ...
]
```

### Lógica de Renderizado

1. **Preparación de Datos:**
   - Ordenar los datos por `ds` de forma ascendente
   - Calcular límites simétricos alrededor de `yhat` si es necesario
   - Separar puntos normales de anomalías

2. **Construcción del Gráfico:**
   - Usar una librería de gráficos interactivos (Plotly, Chart.js, D3.js, etc.)
   - Crear el área sombreada del intervalo de confianza primero (capa base)
   - Dibujar la línea de predicción (yhat) con estilo punteado
   - Dibujar las líneas de límites superior e inferior
   - Dibujar la línea de valores reales (y)
   - Superponer los marcadores de anomalías al final

3. **Estilos y Colores:**
   - Intervalo de confianza: área gris semitransparente
   - Predicción (yhat): línea gris punteada
   - Límites: líneas grises discontinuas
   - Valores reales: línea azul sólida
   - Anomalías: marcadores rojos (triángulos arriba/abajo según posición)

4. **Interactividad:**
   - Tooltips que muestren: fecha, valor real, valor predicho, score de anomalía
   - Zoom y pan habilitados
   - Leyenda clickeable para mostrar/ocultar series
   - Modo hover unificado para comparar valores en el mismo tiempo

### Consideraciones de Rendimiento

- Si hay muchos puntos de datos (>1000), considerar agregación o muestreo
- Implementar virtualización para series muy largas
- Cachear datos procesados en el cliente para evitar recálculos
- Usar WebGL o Canvas para renderizado de grandes volúmenes de datos
""")

st.markdown("---")

st.markdown("""
## Consideraciones Adicionales

- El gráfico debe ser responsivo y adaptarse al contenedor
- Considerar diferentes rangos de tiempo (1h, 6h, 24h, 48h) según selección del usuario
- Implementar actualización automática para datos en tiempo real
- Manejar casos donde no hay datos o no hay anomalías
- Mostrar mensaje informativo cuando no hay datos disponibles
""")
