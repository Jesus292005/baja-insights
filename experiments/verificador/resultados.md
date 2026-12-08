# Resultados del experimento del verificador

## Corrida: solo-codigo

380 textos: 190 con error y 190 sin error.

### Código (checks.py)

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 41 | FN = 149 |
| **Real: sin error** | FP = 0 | VN = 190 |

Figura: `matriz_solo-codigo_codigo.png`

### Métricas

| Métrica | Código (checks.py) |
| --- | --- |
| Exactitud | 0.608 |
| Sensibilidad (TPR) | 0.216 |
| Especificidad (TNR) | 1.000 |
| Tasa de falsos positivos (FPR) | 0.000 |
| Tasa de falsos negativos (FNR) | 0.784 |
| Precisión (PPV) | 1.000 |
| Valor predictivo negativo (NPV) | 0.560 |
| F1-Score | 0.355 |

### Sensibilidad por tipo de error (detectados / total)

| Tipo de error | Código (checks.py) |
| --- | --- |
| equipo | 0/38 (0.000) |
| jugador | 0/38 (0.000) |
| numero | 38/38 (1.000) |
| marcador | 3/38 (0.079) |
| prediccion | 0/38 (0.000) |
