"""
Documentación: Tarjetas de Estado
Explica cómo construir las tarjetas de estado (Sistema Normal/Anomalías, Métricas) desde las tablas SQL
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Tarjetas Estado - Documentación",
    page_icon="",
    layout="wide"
)

st.title("Tarjetas de Estado")
st.markdown("---")

# Mostrar el elemento visual tal como aparece en app.py
st.markdown("### Ejemplo Visual")
st.markdown("Así aparecen las tarjetas de estado en el dashboard:")

# Crear datos de ejemplo
dates = pd.date_range(start='2025-01-01', periods=1000, freq='10min')
variables = ['ARO_FC103', 'ARO_LC101', 'ARO_PC101', 'ARO_TC105']
df_ejemplo = pd.DataFrame({
    'ds': np.repeat(dates, len(variables)),
    'variable': np.tile(variables, len(dates)),
    'y': np.random.normal(100, 10, len(dates) * len(variables)),
    'is_anomaly': np.random.choice([0, 1], size=len(dates) * len(variables), p=[0.95, 0.05]),
    'anomaly_score': np.random.uniform(0, 100, len(dates) * len(variables))
})
df_ejemplo['ds'] = pd.to_datetime(df_ejemplo['ds'])

# Calcular métricas de ejemplo
ultimo_ts = df_ejemplo['ds'].max()
cutoff_2h = ultimo_ts - timedelta(hours=2)
df_recent_2h = df_ejemplo[df_ejemplo['ds'] >= cutoff_2h]
n_anomalies_2h = df_recent_2h['is_anomaly'].sum()
variables_afectadas = df_recent_2h[df_recent_2h['is_anomaly'] == 1]['variable'].nunique() if n_anomalies_2h > 0 else 0
tasa = (n_anomalies_2h / len(df_recent_2h) * 100) if len(df_recent_2h) > 0 else 0

# Mostrar tarjetas
col1, col2, col3, col4 = st.columns(4)

with col1:
    if n_anomalies_2h > 0:
        st.markdown("""
        <div style='background-color: #DC143C; color: white; padding: 1.5rem; border-radius: 12px; text-align: center;'>
            <h2 style='color: white; margin: 0; font-size: 2rem;'>ANOMALÍAS DETECTADAS</h2>
            <p style='font-size: 1rem; margin-top: 0.5rem;'>En las últimas 2 horas</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='background-color: #3DCD58; color: white; padding: 1.5rem; border-radius: 12px; text-align: center;'>
            <h2 style='color: white; margin: 0; font-size: 2rem;'>SISTEMA NORMAL</h2>
            <p style='font-size: 1rem; margin-top: 0.5rem;'>Sin anomalías recientes</p>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style='background-color: #FFFFFF; padding: 1.5rem; border-radius: 12px; border: 2px solid #E5E5E5; text-align: center;'>
        <div style='color: #333333; font-size: 0.9rem; margin-bottom: 0.5rem;'>ANOMALÍAS (2h)</div>
        <div style='color: #DC143C; font-size: 3rem; font-weight: 700;'>{n_anomalies_2h}</div>
        <div style='color: #666666; font-size: 0.8rem; margin-top: 0.5rem;'>Tasa: {tasa:.2f}%</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div style='background-color: #FFFFFF; padding: 1.5rem; border-radius: 12px; border: 2px solid #E5E5E5; text-align: center;'>
        <div style='color: #333333; font-size: 0.9rem; margin-bottom: 0.5rem;'>VARIABLES AFECTADAS</div>
        <div style='color: #2E9A42; font-size: 3rem; font-weight: 700;'>{variables_afectadas}</div>
        <div style='color: #666666; font-size: 0.8rem; margin-top: 0.5rem;'>De {df_ejemplo['variable'].nunique()} totales</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div style='background-color: #FFFFFF; padding: 1.5rem; border-radius: 12px; border: 2px solid #E5E5E5; text-align: center;'>
        <div style='color: #333333; font-size: 0.9rem; margin-bottom: 0.5rem;'>ÚLTIMA ACTUALIZACIÓN</div>
        <div style='color: #333333; font-size: 1.5rem; font-weight: 600; margin-top: 0.5rem;'>
            {ultimo_ts.strftime('%H:%M:%S')}
        </div>
        <div style='color: #666666; font-size: 0.8rem; margin-top: 0.5rem;'>
            {ultimo_ts.strftime('%d/%m/%Y')}
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

st.markdown("""
## Descripción de la Visualización

Las **Tarjetas de Estado** son el elemento principal del dashboard que muestra el estado general del sistema 
de detección de anomalías. Incluyen:

1. **Tarjeta de Estado Principal** - Indica si hay anomalías detectadas o si el sistema está normal
2. **Tarjeta de Anomalías** - Muestra el número total de anomalías en las últimas 2 horas y su tasa
3. **Tarjeta de Variables Afectadas** - Indica cuántas variables tienen anomalías
4. **Tarjeta de Última Actualización** - Muestra el timestamp del último dato procesado

### Características Visuales:
- Tarjeta principal con estado visual destacado (rojo para alertas, verde para normal)
- Tarjetas secundarias con métricas numéricas
- Diseño en grid de 4 columnas
- Información contextual adicional (tasas, totales)
""")

st.markdown("---")

st.markdown("## Datos Necesarios")

st.markdown("""
### Tabla: `anomalies_detector`

Esta tabla contiene todas las detecciones de anomalías realizadas por el modelo Prophet.

**Columnas principales:**
- `ds` - Fecha y hora del punto de datos (DATETIME)
- `variable` - Nombre de la variable de proceso (VARCHAR)
- `y` - Valor real observado (DECIMAL)
- `yhat` - Valor predicho por el modelo (DECIMAL)
- `is_anomaly` - Indicador binario de anomalía (BIT: 0 o 1)
- `anomaly_score` - Score de anomalía de 0 a 100 (DECIMAL)
- `yhat_lower` - Límite inferior del intervalo de confianza (DECIMAL)
- `yhat_upper` - Límite superior del intervalo de confianza (DECIMAL)
- `residual` - Diferencia entre valor real y predicho (DECIMAL)
- `prediction_error_pct` - Error porcentual de predicción (DECIMAL)
""")

st.markdown("---")

st.markdown("## Consultas SQL")

st.markdown("""
### 1. Obtener Estado Actual (Últimas 2 horas)

```sql
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector);
DECLARE @cutoff_2h DATETIME;
SET @cutoff_2h = DATEADD(HOUR, -2, @ultimo_ts);

-- Contar anomalías en últimas 2 horas
SELECT 
    COUNT(*) as n_anomalies_2h,
    COUNT(*) * 100.0 / NULLIF((SELECT COUNT(*) FROM dbo.anomalies_detector WHERE ds >= @cutoff_2h), 0) as tasa_anomalies,
    COUNT(DISTINCT CASE WHEN is_anomaly = 1 THEN variable END) as variables_afectadas,
    (SELECT COUNT(DISTINCT variable) FROM dbo.anomalies_detector) as total_variables,
    @ultimo_ts as ultima_actualizacion
FROM dbo.anomalies_detector
WHERE ds >= @cutoff_2h
    AND is_anomaly = 1;
```

### 2. Verificar si hay Anomalías (Para tarjeta de estado)

```sql
DECLARE @ultimo_ts DATETIME;
SET @ultimo_ts = (SELECT MAX(ds) FROM dbo.anomalies_detector);
DECLARE @cutoff_2h DATETIME;
SET @cutoff_2h = DATEADD(HOUR, -2, @ultimo_ts);

SELECT 
    CASE 
        WHEN COUNT(*) > 0 THEN 1 
        ELSE 0 
    END as hay_anomalias
FROM dbo.anomalies_detector
WHERE ds >= @cutoff_2h
    AND is_anomaly = 1;
```

### 3. Obtener Timestamp de Última Actualización

```sql
SELECT MAX(ds) as ultima_actualizacion
FROM dbo.anomalies_detector;
```
""")

st.markdown("---")

st.markdown("## Implementación Front-End")

st.markdown("""
### Estructura de Datos

El backend debe retornar un objeto JSON con la siguiente estructura:

```json
{
    "estado_sistema": "anomalias_detectadas" | "sistema_normal",
    "n_anomalies_2h": 15,
    "tasa_anomalies": 2.5,
    "variables_afectadas": 3,
    "total_variables": 10,
    "ultima_actualizacion": "2025-01-15T14:30:00"
}
```

### Lógica de Renderizado

1. **Tarjeta de Estado Principal:**
   - Si `estado_sistema == "anomalias_detectadas"`: Mostrar tarjeta roja con mensaje "ANOMALÍAS DETECTADAS"
   - Si `estado_sistema == "sistema_normal"`: Mostrar tarjeta verde con mensaje "SISTEMA NORMAL"
   - El color de fondo y el texto deben cambiar según el estado

2. **Tarjeta de Anomalías:**
   - Mostrar `n_anomalies_2h` como número grande
   - Mostrar `tasa_anomalies` como porcentaje secundario
   - Formatear números con separadores de miles si es necesario

3. **Tarjeta de Variables Afectadas:**
   - Mostrar `variables_afectadas` como número grande
   - Mostrar `total_variables` como contexto secundario

4. **Tarjeta de Última Actualización:**
   - Formatear `ultima_actualizacion` en dos líneas: hora (HH:MM:SS) y fecha (DD/MM/YYYY)
   - Usar formato de fecha local del usuario

### Actualización en Tiempo Real

- Implementar polling cada 30-60 segundos para actualizar las métricas
- Usar WebSockets si se requiere actualización instantánea
- Mostrar indicador de "actualizando" durante la carga de nuevos datos
""")

st.markdown("---")

st.markdown("""
## Consideraciones Adicionales

- Las tarjetas deben ser responsivas y adaptarse a diferentes tamaños de pantalla
- Considerar usar un sistema de grid (CSS Grid o Flexbox) para el layout de 4 columnas
- Los colores de estado (rojo/verde) deben ser accesibles y cumplir con ratios de contraste WCAG
- Implementar animaciones sutiles al cambiar de estado para mejorar la experiencia de usuario
- Cachear los datos en el front-end para evitar recargas innecesarias si no hay cambios
""")
