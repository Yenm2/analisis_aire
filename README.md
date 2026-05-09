# Sistema de Monitoreo: Tráfico Aéreo y Salud Atmosférica

Este proyecto implementa un sistema de procesamiento paralelo para analizar la correlación entre el tráfico aéreo (fuente de emisiones en altitud) y la calidad del aire en tierra.

Compara la calidad del aire en 4 ciudades de México:
- Chihuahua
- CDMX
- Monterrey
- Guadalajara

## Arquitectura del Proyecto

El proyecto está diseñado en base a las siguientes fases:
1. **Fase de Ingesta Concurrente (Asyncio)**: Lectura simultánea de APIs (simuladas de AirLabs y OpenAQ) sin bloquear el flujo principal.
2. **Fase de Distribución y Limpieza (MPI4Py y Pandas)**: Un entorno distribuido donde el Rank 0 es el master y los Ranks 1 al 4 limpian y normalizan los datos de cada ciudad utilizando la altitud de la ciudad.
3. **Fase de Aceleración de Cálculos (CUDA / CuPy)**: Cálculos en GPU (con fallback a CPU/NumPy) para detectar anomalías históricas sobre un conjunto de datos simulado de un millón de registros.
4. **Visualización y Alertas (Dashboard con Streamlit)**: Una interfaz para visualizar alertas de "Salud Atmosférica".

## Requisitos Previos

- Python 3.8 o superior
- MPI (por ejemplo, Microsoft MPI en Windows)
- CUDA instalado si deseas la aceleración por GPU (CuPy). En caso de no tener GPU, el script hace fallback transparente a NumPy.

## Instalación

1. Clona el repositorio
2. Instala las dependencias:
   ```bash
   pip install aiohttp pandas numpy mpi4py streamlit plotly cupy
   ```

## Ejecución

Primero, ejecuta el procesamiento paralelo que recolectará y analizará los datos, creando un archivo `dashboard_data.json`:
```bash
mpiexec -n 5 python pipeline_aire.py
```

Luego, levanta el dashboard interactivo para ver los resultados:
```bash
streamlit run dashboard.py
```
