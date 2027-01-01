"""Weryfikacja adresów w sources.json: python -m curator.check_sources [--sources ...] [--strict]

Pobiera każdy feed, parsuje i raportuje liczbę wpisów oraz datę najnowszego. Kod wyjścia 1 przy --strict,
gdy jakiekolwiek włączone źródło nie działa lub jest puste/nieaktualne (starsze niż --max-age-days).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from . import feeds


def check(sources: list[dict], now: datetime, fetcher: Callable[[str], bytes] = feeds.fetch,
          max_age_days: int = 30) -> list[dict]:
    rows = []
    for src in sources:
        if not src.get("enabled", True):
            rows.append({"name": src["name"], "status": "wyłączone", "ok": True, "items": 0, "newest": None})
            continue
        try:
            items = feeds.parse_feed(fetcher(src["url"]))
        except Exception as exc:  # noqa: BLE001
            rows.append({"name": src["name"], "status": f"BŁĄD {type(exc).__name__}: {exc}", "ok": False, "items": 0, "newest": None})
            continue
        dates = [i.published for i in items if i.published]
        newest = max(dates) if dates else None
        if not items:
            status, ok = "PUSTE", False
        elif newest is None or newest < now - timedelta(days=max_age_days):
            status, ok = "NIEAKTUALNE", False
        else:
            status, ok = "OK", True
        rows.append({"name": src["name"], "status": status, "ok": ok, "items": len(items),
                     "newest": newest.isoformat() if newest else None})
    return rows


def main(argv: list[str] | None = None, fetcher: Callable[[str], bytes] = feeds.fetch) -> int:
    ap = argparse.ArgumentParser(prog="curator.check_sources")
    ap.add_argument("--sources", default="curator/sources.json")
    ap.add_argument("--max-age-days", type=int, default=30)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    sources = json.loads(Path(args.sources).read_text(encoding="utf-8"))
    rows = check(sources, datetime.now(timezone.utc), fetcher, args.max_age_days)
    print("| źródło | status | wpisów | najnowszy |\n|---|---|---|---|")
    for r in rows:
        print(f"| {r['name']} | {r['status']} | {r['items']} | {r['newest'] or '-'} |")
    bad = [r for r in rows if not r["ok"]]
    return 1 if (bad and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
