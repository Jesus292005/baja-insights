# Experimento: el verificador como clasificador

Mide qué tan bien detectan los errores de hecho las dos capas que revisan los textos de los gráficos. Lo hace con las métricas de una matriz de confusión: exactitud, sensibilidad, especificidad, FPR, FNR, precisión, NPV y F1.

- **Código** (`agents/baja_agents/checks.py`): rechaza números que no están en el insight, estadísticas con el valor equivocado y marcadores escritos al revés.
- **Agente verificador** (`agents/baja_agents/verifier.py`): lee las cuatro versiones de cada gráfico y marca las afirmaciones que contradicen los datos.

Este experimento no modifica nada en `agents/`: solo lo importa.

## Conjunto de datos

`conjunto.json` tiene **380 textos**, que son los 95 gráficos de `f091` y `m001` en sus cuatro versiones (aficionado y analista, español e inglés).

En cada gráfico, dos versiones quedan como están y a las otras dos se les mete **un error por código**. Así el conjunto queda 50/50: 190 textos con error y 190 sin error. La **clase positiva** es "el texto tiene un error".

| Tipo de error | Qué hace | Ejemplo |
| --- | --- | --- |
| `equipo` | Cambia el nombre de un equipo por el del rival | "Beltrán impulsa a ~~Bahía FC~~ Real Cardón" |
| `jugador` | Pone a un jugador que no participó en la jugada | "~~Félix~~ Montaño está por todas partes" |
| `numero` | Cambia un número | "Rosas suma ~~9~~ 12 recuperaciones" |
| `marcador` | Suma un gol a un lado del marcador | "mientras el partido marca ~~0-0~~ 0-1" |
| `prediccion` | Agrega una frase que predice el resultado | "Todo indica que se llevarán la victoria." |

Hay 38 textos de cada tipo. La semilla es fija (`--seed 2026`), así que el conjunto siempre sale igual.

## Cómo correrlo

Desde la raíz del repositorio, con el entorno de `agents/` activado:

```powershell
# 1. Construir el conjunto (ya viene generado; solo hace falta si se cambia algo)
python experiments/verificador/construir_conjunto.py

# 2a. Solo la capa de código (no usa Azure)
python experiments/verificador/evaluar.py --solo-codigo

# 2b. Código + verificador en Foundry (usa FOUNDRY_PROJECT_ENDPOINT y FOUNDRY_MODEL de agents/.env)
az login
python experiments/verificador/evaluar.py --etiqueta gpt-4.1-mini

# 3. Matriz de confusión y métricas (resultados.md y una imagen PNG por matriz)
python experiments/verificador/metricas.py experiments/verificador/predicciones_gpt-4.1-mini.json
```

Para las imágenes hace falta matplotlib: `pip install matplotlib`.

**Costo:** el paso 2b hace una llamada por gráfico, 95 en total, unos centavos de dólar. Las respuestas quedan en la caché de `agents/.cache`, así que si se vuelve a correr no se repiten las llamadas.

**Opcional: modelo abierto contra modelo comercial.** Si en Foundry se despliega un modelo abierto, se puede comparar con el comercial:

```powershell
python experiments/verificador/evaluar.py --modelo <nombre-del-despliegue> --etiqueta <nombre-corto>
python experiments/verificador/metricas.py experiments/verificador/predicciones_gpt-4.1-mini.json experiments/verificador/predicciones_<nombre-corto>.json
```

Algunos modelos abiertos no aceptan respuestas con esquema JSON. Si un gráfico falla, sus textos quedan fuera de las métricas y el reporte lo indica.

**`--json-en-prompt`.** Llama-3.3-70B-Instruct y Phi-4 en Foundry ignoran el esquema que el verificador manda como `response_format` y contestan en prosa, así que las 95 llamadas fallaban. Con esta opción, `evaluar.py` quita `response_format`, agrega a las instrucciones del verificador el formato JSON esperado y toma el primer objeto JSON de la respuesta. Las instrucciones y los datos son los mismos, salvo ese párrafo final. No cambia nada en `agents/`: el envoltorio (`JsonInPrompt`) vive en `evaluar.py`, y sus respuestas se guardan en caché aparte.

```powershell
python experiments/verificador/evaluar.py --modelo llama-3.3-70b-baja-insights --etiqueta llama-3.3-70b --json-en-prompt --concurrency 1
python experiments/verificador/evaluar.py --modelo phi-4-baja-insights --etiqueta phi-4 --json-en-prompt --concurrency 1
```

`--concurrency 1` porque en una suscripción de estudiante la cuota de estos modelos es de 20 mil tokens por minuto.

**Los segundos por gráfico de `resultados.md` no son latencia.** En la corrida de gpt-4.1-mini incluyen la espera en la cola (4 llamadas a la vez). En Llama y Phi-4, la primera corrida dejó un gráfico sin respuesta y se completó con una segunda corrida que leyó los otros 94 de la caché, así que ahí `resultados.md` dice "1 llamadas" y el tiempo es el de leer la caché. En total, cada modelo hizo 95 llamadas.

Modelos abiertos que se intentaron en la suscripción de Azure for Students:

| Modelo | Resultado |
| --- | --- |
| Llama-3.3-70B-Instruct (Meta) | Desplegado; funciona con `--json-en-prompt` |
| Phi-4 (Microsoft) | Desplegado; funciona con `--json-en-prompt` |
| Mistral Small 3.1 | No se puede: se contrata por Marketplace y una suscripción gratuita no lo permite |
| Llama 4 Scout | No se puede: Marketplace no lo ofrece en la región de la cuenta (MX) |
| DeepSeek-V3.2, Llama 4 Maverick | Sin cuota en la suscripción |

## Resultado de la capa de código (ya corrido)

| | Predicción: con error | Predicción: sin error |
| --- | --- | --- |
| **Real: con error** | VP = 41 | FN = 149 |
| **Real: sin error** | FP = 0 | VN = 190 |

- **Exactitud:** 0.608
- **Sensibilidad:** 0.216
- **Especificidad:** 1.000
- **Precisión:** 1.000
- **F1:** 0.355

El código detecta los 38 números cambiados y 3 de los 38 marcadores alterados. No detecta ninguno de los otros tres tipos (equipo, jugador y predicción), porque para eso hace falta entender el texto. Esos errores son el trabajo del verificador.

## Limitaciones

- **Errores sintéticos:** los errores los mete el código. No son errores reales del modelo, aunque imitan los que el verificador debe atrapar.
- **Especificidad optimista:** los textos sin error ya habían pasado por estas mismas dos capas cuando se generaron, así que es más fácil que aquí también pasen.
- **Una sola semilla:** todo el conjunto sale de una semilla. Con más tiempo, convendría repetir el experimento con varias.
