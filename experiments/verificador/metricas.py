"""Confusion matrix and performance metrics of the fact-checking layers.

    python experiments/verificador/metricas.py experiments/verificador/predicciones_gpt-4.1-mini.json
    python experiments/verificador/metricas.py predicciones_a.json predicciones_b.json   # compare runs

Positive class (1): the text has an error. For every run and layer (codigo, verificador, and both
together) it prints and saves:
- the confusion matrix (TP, FN, FP, TN);
- accuracy, sensitivity, specificity, FPR, FNR, precision (PPV), NPV and F1;
- the sensitivity per error type, i.e. which errors each layer catches.
Results go to resultados.md and, if matplotlib is installed, one PNG per confusion matrix.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TYPES = ("equipo", "jugador", "numero", "marcador", "prediccion")
LAYERS = {"codigo": "Código (checks.py)", "verificador": "Agente verificador", "combinado": "Código + verificador"}
METRICS = [
    ("Exactitud", lambda c: div(c["TP"] + c["TN"], c["TP"] + c["TN"] + c["FP"] + c["FN"])),
    ("Sensibilidad (TPR)", lambda c: div(c["TP"], c["TP"] + c["FN"])),
    ("Especificidad (TNR)", lambda c: div(c["TN"], c["TN"] + c["FP"])),
    ("Tasa de falsos positivos (FPR)", lambda c: div(c["FP"], c["FP"] + c["TN"])),
    ("Tasa de falsos negativos (FNR)", lambda c: div(c["FN"], c["FN"] + c["TP"])),
    ("Precisión (PPV)", lambda c: div(c["TP"], c["TP"] + c["FP"])),
    ("Valor predictivo negativo (NPV)", lambda c: div(c["TN"], c["TN"] + c["FN"])),
    ("F1-Score", lambda c: f1(c)),
]


def div(a: float, b: float) -> float:
    return a / b if b else math.nan


def f1(c: dict) -> float:
    p = div(c["TP"], c["TP"] + c["FP"])
    r = div(c["TP"], c["TP"] + c["FN"])
    return div(2 * p * r, p + r) if not (math.isnan(p) or math.isnan(r)) else math.nan


def fmt(x: float) -> str:
    return "—" if math.isnan(x) else f"{x:.3f}"


def predictions(row: dict, layer: str) -> int | None:
    if layer == "codigo":
        return row["pred_codigo"]
    verifier = row.get("pred_verificador")
    if verifier is None:
        return None
    return verifier if layer == "verificador" else int(row["pred_codigo"] or verifier)


def confusion(rows: list[dict], layer: str) -> tuple[dict, int]:
    c = {"TP": 0, "FN": 0, "FP": 0, "TN": 0}
    missing = 0
    for row in rows:
        pred = predictions(row, layer)
        if pred is None:
            missing += 1
            continue
        key = ("TP" if pred else "FN") if row["label"] else ("FP" if pred else "TN")
        c[key] += 1
    return c, missing


def by_type(rows: list[dict], layer: str) -> dict[str, tuple[int, int]]:
    out = defaultdict(lambda: [0, 0])
    for row in rows:
        pred = predictions(row, layer)
        if row["label"] and pred is not None:
            out[row["error"]][0] += pred
            out[row["error"]][1] += 1
    return {t: tuple(out[t]) for t in TYPES if t in out}


def plot(c: dict, title: str, path: Path) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    matrix = [[c["TP"], c["FN"]], [c["FP"], c["TN"]]]
    fig, ax = plt.subplots(figsize=(3.6, 3.2), dpi=300)
    ax.imshow(matrix, cmap="Blues")
    labels = [["VP", "FN"], ["FP", "VN"]]
    top = max(max(r) for r in matrix) or 1
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{labels[i][j]}\n{matrix[i][j]}", ha="center", va="center", fontsize=10,
                    color="white" if matrix[i][j] > top / 2 else "black")
    ax.set_xticks([0, 1], ["Con error", "Sin error"])
    ax.set_yticks([0, 1], ["Con error", "Sin error"])
    ax.set_xlabel("Predicción")
    ax.set_ylabel("Etiqueta real")
    ax.set_title(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("predicciones", nargs="+", help="one or more predicciones_*.json from evaluar.py")
    parser.add_argument("--out", default=str(HERE / "resultados.md"))
    args = parser.parse_args()

    lines = ["# Resultados del experimento del verificador", ""]
    summary = []
    for path in map(Path, args.predicciones):
        data = json.loads(path.read_text(encoding="utf-8"))
        rows, meta = data["textos"], data["meta"]
        run = path.stem.removeprefix("predicciones_")
        positives = sum(r["label"] for r in rows)
        lines += [f"## Corrida: {run}", "",
                  f"{len(rows)} textos: {positives} con error y {len(rows) - positives} sin error."]
        if "modelo" in meta:
            calls = meta["llamadas"]
            lines.append(f"Modelo: {meta['modelo']}. {meta['graficos'] - meta['graficos_sin_respuesta']} de "
                         f"{meta['graficos']} gráficos revisados, {calls['calls']} llamadas, "
                         f"{calls['failures']} fallos, {meta['segundos_promedio']} s promedio por gráfico.")
        lines.append("")
        layers = ["codigo"] + (["verificador", "combinado"] if "modelo" in meta else [])
        results = {}
        for layer in layers:
            c, missing = confusion(rows, layer)
            results[layer] = c
            figure = HERE / f"matriz_{run}_{layer}.png"
            drawn = plot(c, f"{LAYERS[layer]} ({run})", figure)
            lines += [f"### {LAYERS[layer]}", "",
                      "| | Predicción: con error | Predicción: sin error |", "| --- | --- | --- |",
                      f"| **Real: con error** | VP = {c['TP']} | FN = {c['FN']} |",
                      f"| **Real: sin error** | FP = {c['FP']} | VN = {c['TN']} |", ""]
            if missing:
                lines += [f"{missing} textos sin predicción (la llamada al modelo falló) quedan fuera.", ""]
            if drawn:
                lines += [f"Figura: `{figure.name}`", ""]
        lines += ["### Métricas", "", "| Métrica | " + " | ".join(LAYERS[l] for l in layers) + " |",
                  "| --- |" + " --- |" * len(layers)]
        for name, metric in METRICS:
            lines.append(f"| {name} | " + " | ".join(fmt(metric(results[l])) for l in layers) + " |")
        lines += ["", "### Sensibilidad por tipo de error (detectados / total)", "",
                  "| Tipo de error | " + " | ".join(LAYERS[l] for l in layers) + " |",
                  "| --- |" + " --- |" * len(layers)]
        types = {l: by_type(rows, l) for l in layers}
        for t in TYPES:
            cells = []
            for l in layers:
                hit, total = types[l].get(t, (0, 0))
                cells.append(f"{hit}/{total} ({fmt(div(hit, total))})")
            lines.append(f"| {t} | " + " | ".join(cells) + " |")
        lines.append("")
        for l in layers:
            summary.append((run, LAYERS[l], {name: metric(results[l]) for name, metric in METRICS}))

    if len(args.predicciones) > 1:
        lines += ["## Comparación", "", "| Corrida | Capa | Exactitud | Sensibilidad | Especificidad | Precisión | F1 |",
                  "| --- | --- | --- | --- | --- | --- | --- |"]
        for run, layer, m in summary:
            lines.append(f"| {run} | {layer} | {fmt(m['Exactitud'])} | {fmt(m['Sensibilidad (TPR)'])} | "
                         f"{fmt(m['Especificidad (TNR)'])} | {fmt(m['Precisión (PPV)'])} | {fmt(m['F1-Score'])} |")
        lines.append("")

    text = "\n".join(lines)
    Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
