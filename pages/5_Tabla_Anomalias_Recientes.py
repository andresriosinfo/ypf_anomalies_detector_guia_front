"""
Documentación: Tabla de Anomalías Recientes
Explica cómo construir la tabla de anomalías recientes desde las tablas SQL
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Tabla Anomalías Recientes - Documentación",
    page_icon="",
    layout="wide"
)

st.title("Tabla de Anomalías Recientes")
st.markdown("---")

# Mostrar el elemento visual tal como aparece en app.py
st.markdown("### Ejemplo Visual")
st.markdown("Así aparece la tabla de anomalías recientes en el dashboard:")

# Crear datos de ejemplo
dates = pd.date_range(start='2025-01-15 20:00:00', periods=10, freq='30min')
df_ejemplo = pd.DataFrame({
    'ds': dates,
    'variable': np.random.choice(['ARO_FC103', 'ARO_LC101', 'ARO_PC101'], 10),
    'y': np.random.normal(100, 10, 10),
    'yhat': np.random.normal(100, 8, 10),
    'anomaly_score': np.random.uniform(50, 95, 10),
    'prediction_error_pct': np.random.uniform(5, 25, 10)
})
df_ejemplo['ds'] = pd.to_datetime(df_ejemplo['ds'])
df_ejemplo = df_ejemplo.sort_values('ds', ascending=False)

# Formatear para visualización
df_display = df_ejemplo[['ds', 'variable', 'y', 'yhat', 'anomaly_score', 'prediction_error_pct']].copy()
df_display['ds'] = df_display['ds'].dt.strftime('%Y-%m-%d %H:%M:%S')
df_display = df_display.round(2)

st.dataframe(df_display, use_container_width=True, hide_index=True)

st.markdown("---")

st.markdown("""
## Descripción de la Visualización

La **Tabla de Anomalías Recientes** es una tabla de datos que muestra las anomalías detectadas más recientes 
con información detallada de cada una. Permite a los usuarios revisar y analizar anomalías específicas.

### Características Visuales:
- Tabla con filas para cada anomalía
- Columnas con información clave: fecha, variable, valores, scores
- Ordenamiento por fecha descendente (más recientes primero)
- Formato numérico consistente
- Scroll horizontal si hay muchas columnas
- Posibilidad de ordenar por columnas

### Columnas Principales:
- **Fecha/Hora (ds)** - Timestamp de la anomalía
- **Variable** - Nombre de la variable de proceso
- **Valor Real (y)** - Valor observado que causó la anomalía
- **Valor Predicho (yhat)** - Valor que el modelo esperaba
- **Anomaly Score** - Score de 0-100 que indica la severidad
- **Error de Predicción %** - Porcentaje de error entre real y predicho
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
- `anomaly_score` - Score de anomalía (DECIMAL)
- `prediction_error_pct` - Error porcentual (DECIMAL)
- `is_anomaly` - Indicador de anomalía (BIT)
- `residual` - Diferencia entre real y predicho (DECIMAL) - opcional
- `yhat_lower` - Límite inferior (DECIMAL) - opcional
- `yhat_upper` - Límite superior (DECIMAL) - opcional
""")

st.markdown("---")

st.markdown("## Consultas SQL")

st.markdown("""
### 1. Obtener Anomalías Recientes (Con Filtro de Score Mínimo)

```sql
DECLARE @score_minimo DECIMAL(5,2) = 50.0;
DECLARE @limite_registros INT = 50;

SELECT TOP (@limite_registros)
    ds,
    variable,
    y,
    yhat,
    anomaly_score,
    prediction_error_pct,
    residual,
    yhat_lower,
    yhat_upper
FROM dbo.anomalies_detector
WHERE is_anomaly = 1
    AND anomaly_score >= @score_minimo
ORDER BY ds DESC;
```

### 2. Obtener Anomalías Recientes (Últimas N Horas)

```sql
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector);
DECLARE @horas INT = 24;
DECLARE @cutoff DATETIME;
SET @cutoff = DATEADD(HOUR, -@horas, @ultimo_ts);
DECLARE @score_minimo DECIMAL(5,2) = 50.0;

SELECT 
    ds,
    variable,
    y,
    yhat,
    anomaly_score,
    prediction_error_pct,
    residual,
    ABS(y - yhat) as diferencia_absoluta,
    CASE 
        WHEN y > yhat_upper THEN 'Por encima del límite'
        WHEN y < yhat_lower THEN 'Por debajo del límite'
        ELSE 'Residual alto'
    END as tipo_anomalia
FROM dbo.anomalies_detector
WHERE ds >= @cutoff
    AND is_anomaly = 1
    AND anomaly_score >= @score_minimo
ORDER BY ds DESC, anomaly_score DESC;
```

### 3. Obtener Anomalías Recientes con Información Adicional

```sql
DECLARE @score_minimo DECIMAL(5,2) = 50.0;
DECLARE @limite_registros INT = 50;

SELECT TOP (@limite_registros)
    a.ds,
    a.variable,
    a.y,
    a.yhat,
    a.anomaly_score,
    a.prediction_error_pct,
    a.residual,
    a.yhat_lower,
    a.yhat_upper,
    CASE 
        WHEN a.y > a.yhat_upper THEN 'Alto'
        WHEN a.y < a.yhat_lower THEN 'Bajo'
        ELSE 'Residual'
    END as tipo_anomalia,
    DATEDIFF(MINUTE, a.ds, GETDATE()) as minutos_desde_ahora
FROM dbo.anomalies_detector a
WHERE a.is_anomaly = 1
    AND a.anomaly_score >= @score_minimo
ORDER BY a.ds DESC, a.anomaly_score DESC;
```

### 4. Obtener Anomalías Recientes Agrupadas por Variable

```sql
DECLARE @score_minimo DECIMAL(5,2) = 50.0;
DECLARE @limite_registros INT = 50;

WITH anomalias_ranked AS (
    SELECT 
        ds,
        variable,
        y,
        yhat,
        anomaly_score,
        prediction_error_pct,
        ROW_NUMBER() OVER (PARTITION BY variable ORDER BY ds DESC) as rn
    FROM dbo.anomalies_detector
    WHERE is_anomaly = 1
        AND anomaly_score >= @score_minimo
)
SELECT 
    ds,
    variable,
    y,
    yhat,
    anomaly_score,
    prediction_error_pct
FROM anomalias_ranked
WHERE rn <= 5  -- Top 5 más recientes por variable
ORDER BY ds DESC;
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
        "ds": "2025-01-15T23:45:00",
        "variable": "ARO_FC103",
        "y": 125.5,
        "yhat": 100.2,
        "anomaly_score": 85.3,
        "prediction_error_pct": 25.2,
        "residual": 25.3,
        "yhat_lower": 95.0,
        "yhat_upper": 105.4
    },
    ...
]
```

### Lógica de Renderizado

1. **Preparación de Datos:**
   - Formatear fechas a string legible (YYYY-MM-DD HH:MM:SS)
   - Redondear números a 2 decimales
   - Ordenar por fecha descendente
   - Aplicar filtros si existen (score mínimo, período)

2. **Construcción de la Tabla:**
   - Usar componente de tabla de la librería UI (DataTable, Table, etc.)
   - Definir columnas con headers descriptivos
   - Configurar formato de números y fechas
   - Habilitar ordenamiento por columnas si es posible

3. **Columnas y Formato:**
   - **Fecha/Hora**: Formato datetime legible
   - **Variable**: Texto plano
   - **Valor Real (y)**: Número con 2 decimales
   - **Valor Predicho (yhat)**: Número con 2 decimales
   - **Anomaly Score**: Número con 1 decimal, posiblemente con color según severidad
   - **Error %**: Número con 2 decimales, con símbolo %

4. **Interactividad:**
   - Click en fila para ver detalles completos
   - Ordenamiento por columnas
   - Filtros por variable, score, fecha
   - Paginación si hay muchos registros
   - Exportación a CSV/Excel

### Estilos y Colores

- Resaltar filas con scores altos (ej: >75) con color de fondo suave
- Usar colores consistentes con el resto del dashboard
- Alternar colores de filas para mejor legibilidad
- Mostrar tooltips con información adicional al pasar el mouse
""")

st.markdown("---")

st.markdown("""
## Consideraciones Adicionales

- La tabla debe ser responsiva y adaptarse a diferentes tamaños de pantalla
- Considerar virtualización para tablas con muchos registros (>1000)
- Implementar búsqueda y filtros avanzados si es necesario
- Mostrar mensaje cuando no hay anomalías que cumplan los criterios
- Considerar agrupar anomalías por variable si hay muchas
- Implementar actualización automática para datos en tiempo real
- Permitir exportación de datos para análisis posterior
""")
