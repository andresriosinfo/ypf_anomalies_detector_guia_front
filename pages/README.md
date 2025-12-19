# Documentación para Desarrolladores Web

Este directorio contiene páginas de documentación que explican cómo construir cada visualización del dashboard de detección de anomalías desde las tablas SQL.

## Páginas Disponibles

### 1. Análisis de Variable Individual
**Archivo:** `1_Analisis_Variable_Individual.py`

Página funcional que permite analizar en detalle el comportamiento de una sola variable de proceso. Incluye:
- Serie temporal detallada con múltiples métricas
- Análisis de distribución
- Patrones de anomalías
- Estadísticas descriptivas

### 2. Tarjetas de Estado
**Archivo:** `2_Tarjetas_Estado.py`

Documentación sobre cómo construir las tarjetas de estado principal del dashboard:
- Tarjeta de estado del sistema (Normal/Anomalías)
- Tarjeta de número de anomalías
- Tarjeta de variables afectadas
- Tarjeta de última actualización

### 3. Series Temporales de Anomalías
**Archivo:** `3_Series_Temporales_Anomalias.py`

Documentación sobre cómo construir los gráficos de series temporales con detección visual de anomalías:
- Gráfico de valor real vs predicho
- Intervalo de confianza
- Marcadores de anomalías
- Interactividad y tooltips

### 4. Variables con Más Anomalías
**Archivo:** `4_Variables_Mas_Anomalias.py`

Documentación sobre cómo construir el gráfico de barras de variables ordenadas por cantidad de anomalías:
- Consultas SQL para obtener top variables
- Gráfico de barras con ordenamiento
- Tooltips con información adicional

### 5. Tabla de Anomalías Recientes
**Archivo:** `5_Tabla_Anomalias_Recientes.py`

Documentación sobre cómo construir la tabla de anomalías recientes:
- Consultas SQL con filtros
- Formato de tabla
- Ordenamiento y paginación
- Exportación de datos

### 6. Análisis de Variable Individual - Documentación
**Archivo:** `6_Analisis_Variable_Individual_Doc.py`

Documentación técnica sobre cómo implementar la página de análisis de variable individual:
- Estructura de datos requerida
- Consultas SQL para todas las visualizaciones
- Guías de implementación front-end
- Consideraciones de rendimiento

## Estructura de Cada Página de Documentación

Cada página de documentación incluye:

1. **Ejemplo Visual** - Muestra cómo se ve la visualización en el dashboard
2. **Descripción** - Explica qué es y para qué sirve
3. **Datos Necesarios** - Lista las tablas y columnas SQL requeridas
4. **Consultas SQL** - Proporciona ejemplos de consultas SQL para obtener los datos
5. **Implementación Front-End** - Guías conceptuales sobre cómo construir la visualización
6. **Consideraciones Adicionales** - Notas sobre rendimiento, responsividad, etc.

## Tabla Principal: `anomalies_detector`

Todas las visualizaciones se basan en la tabla `anomalies_detector` que contiene:

- `ds` - Fecha y hora (DATETIME)
- `variable` - Nombre de la variable (VARCHAR)
- `y` - Valor real observado (DECIMAL)
- `yhat` - Valor predicho por el modelo (DECIMAL)
- `yhat_lower` - Límite inferior del intervalo (DECIMAL)
- `yhat_upper` - Límite superior del intervalo (DECIMAL)
- `residual` - Diferencia entre real y predicho (DECIMAL)
- `is_anomaly` - Indicador de anomalía (BIT: 0 o 1)
- `anomaly_score` - Score de anomalía 0-100 (DECIMAL)
- `prediction_error_pct` - Error porcentual (DECIMAL)
- `outside_interval` - Fuera del intervalo (BIT)
- `high_residual` - Residual alto (BIT)

## Notas para Desarrolladores

- Todas las consultas SQL están optimizadas con índices en `ds`, `variable`, e `is_anomaly`
- Las consultas incluyen filtros de tiempo para mejorar el rendimiento
- Los ejemplos de código front-end son conceptuales, no código específico
- Se recomienda implementar cacheo y actualización incremental para datos en tiempo real
- Considerar usar WebSockets para actualizaciones en tiempo real en lugar de polling
