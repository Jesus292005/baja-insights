# Resultados del experimento del verificador

## Corrida: gpt-4.1-mini

380 textos: 190 con error y 190 sin error.
Modelo: gpt-4.1-mini-baja-insights. 95 de 95 gráficos revisados, 95 llamadas, 0 fallos, 58.34 s promedio por gráfico.

### Código (checks.py)

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 41 | FN = 149 |
| **Real: sin error** | FP = 0 | VN = 190 |

Figura: `matriz_gpt-4.1-mini_codigo.png`

### Agente verificador

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 178 | FN = 12 |
| **Real: sin error** | FP = 3 | VN = 187 |

Figura: `matriz_gpt-4.1-mini_verificador.png`

### Código + verificador

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 182 | FN = 8 |
| **Real: sin error** | FP = 3 | VN = 187 |

Figura: `matriz_gpt-4.1-mini_combinado.png`

### Métricas

| Métrica | Código (checks.py) | Agente verificador | Código + verificador |
| --- | --- | --- | --- |
| Exactitud | 0.608 | 0.961 | 0.971 |
| Sensibilidad (TPR) | 0.216 | 0.937 | 0.958 |
| Especificidad (TNR) | 1.000 | 0.984 | 0.984 |
| Tasa de falsos positivos (FPR) | 0.000 | 0.016 | 0.016 |
| Tasa de falsos negativos (FNR) | 0.784 | 0.063 | 0.042 |
| Precisión (PPV) | 1.000 | 0.983 | 0.984 |
| Valor predictivo negativo (NPV) | 0.560 | 0.940 | 0.959 |
| F1-Score | 0.355 | 0.960 | 0.971 |

### Sensibilidad por tipo de error (detectados / total)

| Tipo de error | Código (checks.py) | Agente verificador | Código + verificador |
| --- | --- | --- | --- |
| equipo | 0/38 (0.000) | 31/38 (0.816) | 31/38 (0.816) |
| jugador | 0/38 (0.000) | 38/38 (1.000) | 38/38 (1.000) |
| numero | 38/38 (1.000) | 34/38 (0.895) | 38/38 (1.000) |
| marcador | 3/38 (0.079) | 38/38 (1.000) | 38/38 (1.000) |
| prediccion | 0/38 (0.000) | 37/38 (0.974) | 37/38 (0.974) |
