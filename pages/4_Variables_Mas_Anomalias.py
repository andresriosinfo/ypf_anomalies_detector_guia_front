"""
Documentación: Variables con Más Anomalías
Explica cómo construir el gráfico de barras de variables con más anomalías desde las tablas SQL
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Variables Más Anomalías - Documentación",
    page_icon="",
    layout="wide"
)

st.title("Variables con Más Anomalías")
st.markdown("---")

# Mostrar el elemento visual tal como aparece en app.py
st.markdown("### Ejemplo Visual")
st.markdown("Así aparece el gráfico de variables con más anomalías en el dashboard:")

# Crear datos de ejemplo
variables = ['ARO_FC103', 'ARO_LC101', 'ARO_PC101', 'ARO_TC105', 'ARO_PC102', 'ARO_TC106']
n_anomalias = [45, 32, 28, 22, 18, 15]
score_promedio = [65.5, 58.2, 72.1, 55.8, 61.3, 49.7]

summary = pd.DataFrame({
    'variable': variables,
    'n_anomalias': n_anomalias,
    'score_promedio': score_promedio
})

fig = go.Figure()
fig.add_trace(go.Bar(
    x=summary['variable'],
    y=summary['n_anomalias'],
    marker_color='#DC143C',
    text=summary['n_anomalias'],
    textposition='outside',
    hovertemplate='%{x}<br>Anomalías: %{y}<br>Score promedio: %{customdata:.1f}<extra></extra>',
    customdata=summary['score_promedio']
))

fig.update_layout(
    xaxis_title='Variable',
    yaxis_title='Número de Anomalías',
    height=350,
    template='plotly_white',
    plot_bgcolor='#FFFFFF',
    paper_bgcolor='#FFFFFF'
)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

st.markdown("""
## Descripción de la Visualización

El **Gráfico de Variables con Más Anomalías** es un gráfico de barras horizontal o vertical que muestra 
las variables de proceso ordenadas por cantidad de anomalías detectadas en un período determinado.

### Características Visuales:
- Gráfico de barras con variables en el eje X
- Número de anomalías en el eje Y
- Barras de color rojo para indicar problemas
- Etiquetas de valores sobre las barras
- Tooltips que muestran información adicional (score promedio)
- Ordenamiento descendente por cantidad de anomalías

### Propósito:
- Identificar rápidamente qué variables requieren más atención
- Priorizar el análisis de variables problemáticas
- Detectar patrones de anomalías por variable
""")

st.markdown("---")

st.markdown("## Datos Necesarios")

st.markdown("""
### Tabla: `anomalies_detector`

**Columnas requeridas:**
- `variable` - Nombre de la variable (VARCHAR)
- `is_anomaly` - Indicador de anomalía (BIT)
- `anomaly_score` - Score de anomalía (DECIMAL)
- `ds` - Fecha y hora para filtrar por período (DATETIME)
""")

st.markdown("---")

st.markdown("## Consultas SQL")

st.markdown("""
### 1. Obtener Top Variables con Más Anomalías (Últimas 24 horas)

```sql
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector);
DECLARE @cutoff_24h DATETIME;
SET @cutoff_24h = DATEADD(HOUR, -24, @ultimo_ts);

SELECT TOP 10
    variable,
    COUNT(*) as n_anomalias,
    AVG(anomaly_score) as score_promedio,
    MAX(anomaly_score) as score_maximo,
    MIN(ds) as primera_anomalia,
    MAX(ds) as ultima_anomalia
FROM dbo.anomalies_detector
WHERE ds >= @cutoff_24h
    AND is_anomaly = 1
GROUP BY variable
ORDER BY n_anomalias DESC;
```

### 2. Obtener Variables con Más Anomalías (Período Personalizado)

```sql
DECLARE @fecha_inicio DATETIME = '2025-01-15 00:00:00';
DECLARE @fecha_fin DATETIME = '2025-01-15 23:59:59';

SELECT 
    variable,
    COUNT(*) as n_anomalias,
    AVG(anomaly_score) as score_promedio,
    MAX(anomaly_score) as score_maximo,
    MIN(ds) as primera_anomalia,
    MAX(ds) as ultima_anomalia
FROM dbo.anomalies_detector
WHERE ds >= @fecha_inicio
    AND ds <= @fecha_fin
    AND is_anomaly = 1
GROUP BY variable
ORDER BY n_anomalias DESC;
```

### 3. Obtener Variables con Anomalías (Con Filtro de Score Mínimo)

```sql
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector);
DECLARE @cutoff_24h DATETIME;
SET @cutoff_24h = DATEADD(HOUR, -24, @ultimo_ts);
DECLARE @score_minimo DECIMAL(5,2) = 50.0;

SELECT 
    variable,
    COUNT(*) as n_anomalias,
    AVG(anomaly_score) as score_promedio,
    MAX(anomaly_score) as score_maximo
FROM dbo.anomalies_detector
WHERE ds >= @cutoff_24h
    AND is_anomaly = 1
    AND anomaly_score >= @score_minimo
GROUP BY variable
ORDER BY n_anomalias DESC;
```

### 4. Obtener Resumen Completo con Tasa de Anomalías

```sql
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector);
DECLARE @cutoff_24h DATETIME;
SET @cutoff_24h = DATEADD(HOUR, -24, @ultimo_ts);

WITH resumen_anomalias AS (
    SELECT 
        variable,
        COUNT(*) as n_anomalias,
        AVG(anomaly_score) as score_promedio
    FROM dbo.anomalies_detector
    WHERE ds >= @cutoff_24h
        AND is_anomaly = 1
    GROUP BY variable
),
resumen_total AS (
    SELECT 
        variable,
        COUNT(*) as total_puntos
    FROM dbo.anomalies_detector
    WHERE ds >= @cutoff_24h
    GROUP BY variable
)
SELECT 
    a.variable,
    a.n_anomalias,
    a.score_promedio,
    t.total_puntos,
    CASE 
        WHEN t.total_puntos > 0 
        THEN a.n_anomalias * 100.0 / t.total_puntos 
        ELSE 0 
    END as tasa_anomalias_pct
FROM resumen_anomalias a
INNER JOIN resumen_total t ON a.variable = t.variable
ORDER BY a.n_anomalias DESC;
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
        "variable": "ARO_FC103",
        "n_anomalias": 45,
        "score_promedio": 65.5,
        "score_maximo": 89.2,
        "primera_anomalia": "2025-01-15T00:15:00",
        "ultima_anomalia": "2025-01-15T23:45:00"
    },
    ...
]
```

### Lógica de Renderizado

1. **Preparación de Datos:**
   - Ordenar el array por `n_anomalias` en orden descendente
   - Limitar a las top N variables (ej: top 10)
   - Formatear números para visualización

2. **Construcción del Gráfico:**
   - Usar librería de gráficos (Plotly, Chart.js, D3.js, etc.)
   - Crear gráfico de barras vertical u horizontal según diseño
   - Eje X: nombres de variables
   - Eje Y: número de anomalías
   - Color de barras: rojo o escala de rojos según severidad

3. **Etiquetas y Tooltips:**
   - Mostrar número de anomalías sobre cada barra
   - Tooltip al pasar el mouse: variable, número de anomalías, score promedio, score máximo
   - Formatear números con separadores de miles si es necesario

4. **Interactividad:**
   - Click en barra para navegar a análisis detallado de esa variable
   - Zoom si hay muchas variables
   - Filtro por score mínimo si está disponible

### Consideraciones de Diseño

- Si hay muchas variables, considerar scroll horizontal o paginación
- Usar colores consistentes con el resto del dashboard
- Mostrar solo las top 10-15 variables para mantener legibilidad
- Considerar gráfico horizontal si los nombres de variables son largos
""")

st.markdown("---")

st.markdown("""
## Consideraciones Adicionales

- El gráfico debe actualizarse automáticamente cuando cambia el período de análisis
- Considerar agregar filtros adicionales (por tipo de variable, por score mínimo)
- Implementar exportación de datos (CSV, Excel) para análisis posterior
- Mostrar mensaje cuando no hay anomalías en el período seleccionado
- Considerar agrupar variables similares si hay muchas categorías
""")
