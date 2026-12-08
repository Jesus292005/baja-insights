"""Builds the labelled dataset for the verifier experiment.

    python experiments/verificador/construir_conjunto.py

Takes the graphics already generated for f091 and m001 (four versions each: fan/analyst, es/en).
In every graphic, two of the four versions get one error inserted by code and the other two stay
as they are, so the dataset is balanced 50/50. Label 1 = the text has an error (positive class).

Error types:
- equipo:     a team name is swapped for the other team
- jugador:    a player of the insight is replaced by a player who took no part in it
- numero:     one number of the text is changed
- marcador:   a scoreline gets one more goal on one side (0-1 -> 0-2)
- prediccion: a sentence that predicts the result is added
"""

from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

from baja_insights.roster import Roster

REPO_ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
MATCHES = ("f091", "m001")
VERSIONS = ("fan_es", "analyst_es", "fan_en", "analyst_en")
TYPES = ("equipo", "jugador", "numero", "marcador", "prediccion")

PREDICTION = {
    "es": "Todo indica que se llevarán la victoria.",
    "en": "They look set to win this match.",
}
SCORELINE = re.compile(r"(?<![:\d.])(\d+)\s*-\s*(\d+)(?![:\d%])(?!\.\d)")
CLOCK = re.compile(r"\d+:\d+")
NUMBER = re.compile(r"(?<![\w.:-])(\d+(?:[.,]\d+)?)(?![\w:%-]|[.,]\d)")


def surname(name: str) -> str:
    return name.split(". ", 1)[-1]


def name_pattern(name: str) -> re.Pattern:
    """'S. Leyva' or 'Leyva', as a whole word."""
    return re.compile(rf"(?<![\w.])(?:{re.escape(name)}|{re.escape(surname(name))})(?!\w)")


def swap_team(text: str, roster: Roster, rng: random.Random) -> tuple[str, str] | None:
    found = [t for t in (roster.home, roster.away) if t in text]
    if not found:
        return None
    team = rng.choice(found)
    other = roster.opponent(team)
    return text.replace(team, other, 1), f"{team} -> {other}"


def swap_player(text: str, insight: dict, roster: Roster, rng: random.Random) -> tuple[str, str] | None:
    in_insight = set(insight["players"])
    named = [p for p in insight["players"] if name_pattern(p).search(text)]
    if not named:
        return None
    victim = rng.choice(named)
    outsiders = [p.name for t in (roster.home, roster.away) for p in roster.team_players(t)
                 if p.name not in in_insight and p.position != "POR" and not name_pattern(p.name).search(text)]
    new = rng.choice(outsiders)
    return name_pattern(victim).sub(lambda m: new if "." in m.group(0) else surname(new), text), f"{victim} -> {new}"


def change_number(text: str, rng: random.Random) -> tuple[str, str] | None:
    protected = [m.span() for m in SCORELINE.finditer(text)] + [m.span() for m in CLOCK.finditer(text)]
    candidates = [m for m in NUMBER.finditer(text)
                  if not any(a <= m.start() < b for a, b in protected)]
    if not candidates:
        return None
    m = rng.choice(candidates)
    raw = m.group(1)
    if "." in raw or "," in raw:
        sep = "." if "." in raw else ","
        value = float(raw.replace(",", "."))
        decimals = len(raw.split(sep)[1])
        new = f"{value + rng.choice((1.0, 1.5, 2.0)):.{decimals}f}".replace(".", sep)
    else:
        new = str(int(raw) + rng.choice((2, 3, 4)))
    return text[:m.start(1)] + new + text[m.end(1):], f"{raw} -> {new}"


def change_scoreline(text: str, rng: random.Random) -> tuple[str, str] | None:
    """One more goal for one side. Writing it the other way round (0-1 -> 1-0) is not used: "a 1-0 lead" is
    fair wording for the away team, so it would not be a clear error."""
    candidates = list(SCORELINE.finditer(text))
    if not candidates:
        return None
    m = rng.choice(candidates)
    home, away = int(m.group(1)), int(m.group(2))
    new = f"{home + 1}-{away}" if rng.random() < 0.5 else f"{home}-{away + 1}"
    return text[:m.start()] + new + text[m.end():], f"{m.group(0)} -> {new}"


def add_prediction(text: str, language: str) -> tuple[str, str]:
    sentence = PREDICTION[language]
    return f"{text.rstrip()} {sentence}", sentence


def mutate(kind: str, version: dict, insight: dict, roster: Roster, rng: random.Random) -> dict | None:
    """The version with one error of ``kind`` in its text (or title if the text has nowhere to put it)."""
    language = version["key"].split("_")[1]
    for field in ("text", "title"):
        value = version[field]
        if kind == "equipo":
            result = swap_team(value, roster, rng)
        elif kind == "jugador":
            result = swap_player(value, insight, roster, rng)
        elif kind == "numero":
            result = change_number(value, rng)
        elif kind == "marcador":
            result = change_scoreline(value, rng)
        else:
            result = add_prediction(value, language) if field == "text" else None
        if result and result[0] != value:
            return {**version, field: result[0], "error": kind, "detail": result[1], "field": field}
    return None


def load_graphics(match: str) -> tuple[dict, dict]:
    folder = REPO_ROOT / "data" / match
    insights = {i["insight_id"]: i for i in json.loads((folder / "insights.json").read_text(encoding="utf-8"))}
    graphics: dict[str, dict] = {}
    for o in json.loads((folder / "overlays.json").read_text(encoding="utf-8")):
        if o.get("source_insight"):
            key = f"{o['mode']}_{o['language']}"
            graphics.setdefault(o["source_insight"], {})[key] = {"key": key, "title": o["title"], "text": o["text"]}
    return graphics, insights


def build(seed: int, roster: Roster) -> list[dict]:
    rng = random.Random(seed)
    used = Counter()
    rows = []
    for match in MATCHES:
        graphics, insights = load_graphics(match)
        for iid in sorted(graphics, key=lambda i: (insights[i]["t_s"], i)):
            versions = graphics[iid]
            if set(versions) != set(VERSIONS):
                continue
            insight = insights[iid]
            to_break = set(rng.sample(VERSIONS, 2))
            for key in VERSIONS:
                original = versions[key]
                row = {"id": f"{match}-{iid}-{key}", "match": match, "insight_id": iid, "version": key,
                       "insight_type": insight["type"], "original_title": original["title"],
                       "original_text": original["text"], "title": original["title"], "text": original["text"],
                       "label": 0, "error": None, "detail": None}
                if key in to_break:
                    # the error type used least so far among those that fit this text
                    options = sorted(TYPES, key=lambda t: (used[t], rng.random()))
                    for kind in options:
                        mutated = mutate(kind, original, insight, roster, rng)
                        if mutated:
                            used[kind] += 1
                            row.update(title=mutated["title"], text=mutated["text"], label=1,
                                       error=kind, detail=mutated["detail"])
                            break
                rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--teams", help="teams.json, default: mocks/teams.json")
    parser.add_argument("--out", default=str(HERE / "conjunto.json"))
    args = parser.parse_args()

    rows = build(args.seed, Roster.load(args.teams))
    Path(args.out).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    errors = Counter(r["error"] for r in rows if r["label"])
    print(f"{len(rows)} textos: {sum(r['label'] for r in rows)} con error, {sum(1 - r['label'] for r in rows)} sin error")
    print("por tipo de error:", dict(errors))
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
