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

## Corrida: llama-3.3-70b

380 textos: 190 con error y 190 sin error.
Modelo: llama-3.3-70b-baja-insights. 95 de 95 gráficos revisados, 1 llamadas, 0 fallos, 0.05 s promedio por gráfico.

### Código (checks.py)

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 41 | FN = 149 |
| **Real: sin error** | FP = 0 | VN = 190 |

Figura: `matriz_llama-3.3-70b_codigo.png`

### Agente verificador

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 180 | FN = 10 |
| **Real: sin error** | FP = 4 | VN = 186 |

Figura: `matriz_llama-3.3-70b_verificador.png`

### Código + verificador

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 183 | FN = 7 |
| **Real: sin error** | FP = 4 | VN = 186 |

Figura: `matriz_llama-3.3-70b_combinado.png`

### Métricas

| Métrica | Código (checks.py) | Agente verificador | Código + verificador |
| --- | --- | --- | --- |
| Exactitud | 0.608 | 0.963 | 0.971 |
| Sensibilidad (TPR) | 0.216 | 0.947 | 0.963 |
| Especificidad (TNR) | 1.000 | 0.979 | 0.979 |
| Tasa de falsos positivos (FPR) | 0.000 | 0.021 | 0.021 |
| Tasa de falsos negativos (FNR) | 0.784 | 0.053 | 0.037 |
| Precisión (PPV) | 1.000 | 0.978 | 0.979 |
| Valor predictivo negativo (NPV) | 0.560 | 0.949 | 0.964 |
| F1-Score | 0.355 | 0.963 | 0.971 |

### Sensibilidad por tipo de error (detectados / total)

| Tipo de error | Código (checks.py) | Agente verificador | Código + verificador |
| --- | --- | --- | --- |
| equipo | 0/38 (0.000) | 35/38 (0.921) | 35/38 (0.921) |
| jugador | 0/38 (0.000) | 38/38 (1.000) | 38/38 (1.000) |
| numero | 38/38 (1.000) | 35/38 (0.921) | 38/38 (1.000) |
| marcador | 3/38 (0.079) | 38/38 (1.000) | 38/38 (1.000) |
| prediccion | 0/38 (0.000) | 34/38 (0.895) | 34/38 (0.895) |

## Corrida: phi-4

380 textos: 190 con error y 190 sin error.
Modelo: phi-4-baja-insights. 95 de 95 gráficos revisados, 1 llamadas, 0 fallos, 0.13 s promedio por gráfico.

### Código (checks.py)

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 41 | FN = 149 |
| **Real: sin error** | FP = 0 | VN = 190 |

Figura: `matriz_phi-4_codigo.png`

### Agente verificador

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 162 | FN = 28 |
| **Real: sin error** | FP = 6 | VN = 184 |

Figura: `matriz_phi-4_verificador.png`

### Código + verificador

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 163 | FN = 27 |
| **Real: sin error** | FP = 6 | VN = 184 |

Figura: `matriz_phi-4_combinado.png`

### Métricas

| Métrica | Código (checks.py) | Agente verificador | Código + verificador |
| --- | --- | --- | --- |
| Exactitud | 0.608 | 0.911 | 0.913 |
| Sensibilidad (TPR) | 0.216 | 0.853 | 0.858 |
| Especificidad (TNR) | 1.000 | 0.968 | 0.968 |
| Tasa de falsos positivos (FPR) | 0.000 | 0.032 | 0.032 |
| Tasa de falsos negativos (FNR) | 0.784 | 0.147 | 0.142 |
| Precisión (PPV) | 1.000 | 0.964 | 0.964 |
| Valor predictivo negativo (NPV) | 0.560 | 0.868 | 0.872 |
| F1-Score | 0.355 | 0.905 | 0.908 |

### Sensibilidad por tipo de error (detectados / total)

| Tipo de error | Código (checks.py) | Agente verificador | Código + verificador |
| --- | --- | --- | --- |
| equipo | 0/38 (0.000) | 24/38 (0.632) | 24/38 (0.632) |
| jugador | 0/38 (0.000) | 38/38 (1.000) | 38/38 (1.000) |
| numero | 38/38 (1.000) | 37/38 (0.974) | 38/38 (1.000) |
| marcador | 3/38 (0.079) | 36/38 (0.947) | 36/38 (0.947) |
| prediccion | 0/38 (0.000) | 27/38 (0.711) | 27/38 (0.711) |

## Comparación

| Corrida | Capa | Exactitud | Sensibilidad | Especificidad | Precisión | F1 |
| --- | --- | --- | --- | --- | --- | --- |
| gpt-4.1-mini | Código (checks.py) | 0.608 | 0.216 | 1.000 | 1.000 | 0.355 |
| gpt-4.1-mini | Agente verificador | 0.961 | 0.937 | 0.984 | 0.983 | 0.960 |
| gpt-4.1-mini | Código + verificador | 0.971 | 0.958 | 0.984 | 0.984 | 0.971 |
| llama-3.3-70b | Código (checks.py) | 0.608 | 0.216 | 1.000 | 1.000 | 0.355 |
| llama-3.3-70b | Agente verificador | 0.963 | 0.947 | 0.979 | 0.978 | 0.963 |
| llama-3.3-70b | Código + verificador | 0.971 | 0.963 | 0.979 | 0.979 | 0.971 |
| phi-4 | Código (checks.py) | 0.608 | 0.216 | 1.000 | 1.000 | 0.355 |
| phi-4 | Agente verificador | 0.911 | 0.853 | 0.968 | 0.964 | 0.905 |
| phi-4 | Código + verificador | 0.913 | 0.858 | 0.968 | 0.964 | 0.908 |
