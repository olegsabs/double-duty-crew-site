#!/usr/bin/env python3
"""Visibility score for one run file: python3 geo/score.py geo/runs/2026-12-15.json

Score = points earned / (3 x measured cells) x 100, over non-brand queries only.
Prints the score, coverage and the gap list (measured cells where we score 0), city/service first.
"""
import json
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
queries = {str(q["id"]): q for q in json.load(open(os.path.join(here, "queries.json")))["queries"]}
run = json.load(open(sys.argv[1]))
engines = json.load(open(os.path.join(here, "queries.json")))["engines"]

earned = cells = 0
gaps = []
for qid, r in run["results"].items():
    if queries[qid]["intent"] == "brand":
        continue
    for e in engines:
        v = r.get(e)
        if v is None:
            continue
        cells += 1
        earned += v
        if v == 0:
            gaps.append((queries[qid]["intent"], e, queries[qid]["q"], ", ".join(r.get("top", [])[:3])))
total = len(engines) * sum(1 for q in queries.values() if q["intent"] != "brand")
print(f"{run['date']}: score {100 * earned / (3 * cells) if cells else 0:.1f} / 100 on {cells} measured cells ({100 * cells / total:.0f}% coverage)")
order = {"service": 0, "city": 1, "language": 2, "conversational": 3, "informational": 4}
for g in sorted(gaps, key=lambda g: order.get(g[0], 9)):
    print(f"  gap [{g[1]}] {g[2]}  <- winners: {g[3]}")
