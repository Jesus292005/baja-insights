"""Runs the two fact-checking layers over the labelled dataset and saves what each one predicted.

    # code checks only (no Azure needed)
    python experiments/verificador/evaluar.py --solo-codigo

    # code checks + verifier agent on Foundry (FOUNDRY_PROJECT_ENDPOINT and FOUNDRY_MODEL from agents/.env)
    python experiments/verificador/evaluar.py --etiqueta gpt-4.1-mini

    # another deployment, e.g. an open model from the Foundry catalogue
    python experiments/verificador/evaluar.py --modelo Llama-3.3-70B-Instruct --etiqueta llama-3.3-70b --json-en-prompt

--json-en-prompt is for models that ignore the JSON schema sent as ``response_format`` (Llama 3.3 and Phi-4 on
Foundry answer in prose). The schema goes into the instructions instead and the JSON object is taken from the reply.
The verifier's instructions and the payload are otherwise the same.

The two layers are the same ones the pipeline uses:
- codigo:      agents/baja_agents/checks.py (numbers not in the insight, stats with the wrong value, scoreline
               written backwards). Style checks (length, figures for fans) are left out: they are not facts.
- verificador: the Verifier agent, which reads the four versions of a graphic at once, as in the pipeline.
A text counts as "error detected" (prediction 1) when the layer reports at least one problem for it.
Nothing in agents/ is changed: this script only imports it.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

REPO_ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT / "agents"))

from baja_insights.cli import read_events  # noqa: E402
from baja_insights.engine.tools import MatchQuery  # noqa: E402
from baja_insights.roster import Roster  # noqa: E402

from baja_agents import config, verifier  # noqa: E402
from baja_agents.checks import allowed_numbers, check_variant  # noqa: E402
from baja_agents.config import DEFAULT_CACHE_DIR  # noqa: E402
from baja_agents.llm import LLMRunner  # noqa: E402
from baja_agents.narrator import score_text, slim, with_penalty  # noqa: E402

VERSIONS = ("fan_es", "analyst_es", "fan_en", "analyst_en")
STYLE_PROBLEMS = ("fan text shows", "title has more", "text has more", "empty title", "this goal was a penalty")


def load_match(match: str, roster: Roster) -> tuple[dict, dict]:
    """Insights by id (with the penalty flag) and the scoreline at the time of each one."""
    folder = REPO_ROOT / "data" / match
    insights = json.loads((folder / "insights.json").read_text(encoding="utf-8"))
    events = read_events(folder / "events.jsonl")
    insights = [with_penalty(i, events) for i in insights]
    goals = sorted((i["t_s"], i["facts"]["scoreline"]) for i in insights if i["type"] == "goal_chain")

    def scoreline_at(t_s: int) -> dict:
        score = {"home": 0, "away": 0}
        for goal_t, scoreline in goals:
            if goal_t <= t_s:
                score = scoreline
        return score

    by_id = {i["insight_id"]: i for i in insights}
    return by_id, {iid: scoreline_at(i["t_s"]) for iid, i in by_id.items()}


def code_problems(insight: dict, row: dict, scoreline: dict) -> list[str]:
    allowed = allowed_numbers(insight, {"scoreline": scoreline})
    issues = check_variant(insight, row["title"], row["text"], allowed, mode=row["version"].split("_")[0],
                           scoreline=scoreline)
    return [i for i in issues if not i.startswith(STYLE_PROBLEMS)]


JSON_IN_PROMPT = """
Answer with one JSON object and nothing else: no prose before or after it and no Markdown fences. Its shape:
{"claims": [{"version": "fan_es" | "analyst_es" | "fan_en" | "analyst_en", "claim": "<the claim, quoted from the version>",
"supported": true | false, "why": "<short English sentence>"}]}
"""


def extract_json(text: str) -> str:
    """The first JSON object in a reply that may wrap it in prose or Markdown fences."""
    start = text.find("{")
    if start < 0:
        return text
    try:
        _, end = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError:
        return text
    return text[start:start + end]


class JsonInPrompt:
    """Wraps an agent so the runner gets JSON from a model that ignores ``response_format``."""

    def __init__(self, agent):
        self.agent = agent

    async def run(self, message: str, options: dict | None = None):
        options = {k: v for k, v in (options or {}).items() if k != "response_format"}
        response = await self.agent.run(message, options=options or None)
        return SimpleNamespace(value=None, text=extract_json(response.text or ""))


async def run_verifier(groups: dict, insights: dict, scorelines: dict, roster: Roster, model: str,
                       concurrency: int, max_calls: int, json_in_prompt: bool = False) -> tuple[dict, dict, LLMRunner]:
    runner = LLMRunner(max_calls=max_calls, timeout_s=90, concurrency=concurrency,
                       cache_dir=DEFAULT_CACHE_DIR, model=model, reasoning_effort=config.reasoning_effort())
    instructions = verifier.INSTRUCTIONS + (JSON_IN_PROMPT if json_in_prompt else "")
    agent = config.make_agent(config.make_client(model), "verifier", instructions)
    checker = verifier.Verifier(runner, JsonInPrompt(agent) if json_in_prompt else agent, model)
    if json_in_prompt:
        checker.version += ":json-en-prompt"  # its answers must not share the cache with schema-mode runs
    times: dict[tuple, float] = {}

    async def one(key: tuple, rows: list[dict]):
        match, iid = key
        texts = {r["version"]: {"title": r["title"], "text": r["text"]} for r in rows}
        start = time.perf_counter()
        found = await checker.review(slim(insights[match][iid], roster),
                                     score_text(scorelines[match][iid], roster), texts)
        times[key] = time.perf_counter() - start
        return key, found

    results = await asyncio.gather(*(one(key, rows) for key, rows in groups.items()))
    return dict(results), times, runner


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--conjunto", default=str(HERE / "conjunto.json"))
    parser.add_argument("--solo-codigo", action="store_true", help="only the code checks, no model calls")
    parser.add_argument("--modelo", help="Foundry deployment for the verifier, default: FOUNDRY_VERIFIER_MODEL "
                                         "or FOUNDRY_MODEL from agents/.env")
    parser.add_argument("--etiqueta", help="name of this run in the output file, default: the model name")
    parser.add_argument("--teams", help="teams.json, default: mocks/teams.json")
    parser.add_argument("--json-en-prompt", action="store_true",
                        help="for models that ignore response_format: ask for the JSON in the instructions")
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--max-calls", type=int, default=150)
    args = parser.parse_args()

    rows = json.loads(Path(args.conjunto).read_text(encoding="utf-8"))
    roster = Roster.load(args.teams)
    insights, scorelines = {}, {}
    for match in sorted({r["match"] for r in rows}):
        insights[match], scorelines[match] = load_match(match, roster)

    # layer 1: code checks, one text at a time
    for row in rows:
        insight = insights[row["match"]][row["insight_id"]]
        row["problemas_codigo"] = code_problems(insight, row, scorelines[row["match"]][row["insight_id"]])
        row["pred_codigo"] = int(bool(row["problemas_codigo"]))

    meta = {"conjunto": Path(args.conjunto).name, "textos": len(rows)}
    if args.solo_codigo:
        label = "solo-codigo"
    else:
        # layer 2: the verifier, the four versions of each graphic in one call, as in the pipeline
        model = args.modelo or config.verifier_model_name()
        if not model:
            print("No model: set FOUNDRY_MODEL in agents/.env or pass --modelo", file=sys.stderr)
            return 2
        label = args.etiqueta or model
        groups: dict[tuple, list[dict]] = {}
        for row in rows:
            groups.setdefault((row["match"], row["insight_id"]), []).append(row)
        found, times, runner = asyncio.run(run_verifier(groups, insights, scorelines, roster, model,
                                                        args.concurrency, args.max_calls, args.json_en_prompt))
        failed = 0
        for key, group in groups.items():
            result = found.get(key)
            if result is None:
                failed += 1
            for row in group:
                if result is None:  # the call failed or was skipped: no prediction for these texts
                    row["problemas_verificador"], row["pred_verificador"] = None, None
                else:
                    row["problemas_verificador"] = result.get(row["version"], [])
                    row["pred_verificador"] = int(bool(row["problemas_verificador"]))
                row["segundos_verificador"] = round(times.get(key, 0.0), 2)
        meta.update(modelo=model, json_en_prompt=args.json_en_prompt, llamadas=runner.stats.as_dict(), graficos=len(groups), graficos_sin_respuesta=failed,
                    segundos_promedio=round(sum(times.values()) / max(len(times), 1), 2))
        print(f"verificador ({model}): {len(groups) - failed} de {len(groups)} gráficos revisados, "
              f"{runner.stats.calls} llamadas, {runner.stats.cache_hits} desde caché, {runner.stats.failures} fallos")

    out = HERE / f"predicciones_{label}.json"
    out.write_text(json.dumps({"meta": meta, "textos": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"-> {out}")
    print(f"Siguiente paso: python experiments/verificador/metricas.py {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
