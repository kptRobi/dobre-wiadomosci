"""Użycie: python3 -m curator --sources curator/sources.json --out site [--previous prev/]

Wymaga ANTHROPIC_API_KEY. Wynik: <out>/feed.json (dla apki) i <out>/state.json (pamięć odrzuceń).
Jeśli w --previous leżą feed.json i state.json z poprzedniego przebiegu, są dołączane (nie płacimy drugi raz za te same newsy).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import llm
from .pipeline import load_json, run, write_json


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="curator")
    ap.add_argument("--sources", default="curator/sources.json")
    ap.add_argument("--out", default="site")
    ap.add_argument("--previous", default=None, help="katalog z poprzednim feed.json i state.json")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--max-candidates", type=int, default=150, help="limit newsów wysyłanych do LLM na przebieg")
    ap.add_argument("--no-prefilter", action="store_true", help="wyłącz wstępne weto słów negatywnych")
    args = ap.parse_args(argv)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Brak ANTHROPIC_API_KEY: kurator nie publikuje nic bez oceny LLM.", file=sys.stderr)
        return 2
    sources = json.loads(Path(args.sources).read_text(encoding="utf-8"))
    prev = Path(args.previous) if args.previous else None
    now = datetime.now(timezone.utc)
    judge = llm.make_judge(llm.anthropic_call())
    feed, state, stats = run(sources, now, judge,
                             load_json(prev / "feed.json") if prev else None,
                             load_json(prev / "state.json") if prev else None,
                             max_age_days=args.days, max_candidates=args.max_candidates,
                             prefilter=not args.no_prefilter)
    out = Path(args.out)
    llm_stats = stats["llm"]
    if llm_stats["bledy"] and not llm_stats["tokeny_wejscie"] and stats["przyjete"] == 0 and llm_stats["partie"]:
        print("Wszystkie wywołania LLM nie powiodły się, nie nadpisuję feedu:", llm_stats["bledy"][:3], file=sys.stderr)
        return 1
    write_json(out / "feed.json", feed)
    write_json(out / "state.json", state)
    print(json.dumps({k: v for k, v in stats.items() if k != "bledy"}, ensure_ascii=False))
    for err in stats["bledy"]:
        print("BŁĄD źródła:", err, file=sys.stderr)
    for err in llm_stats["bledy"]:
        print("BŁĄD LLM:", err, file=sys.stderr)
    print(f"Feed: {feed['count']} newsów.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
