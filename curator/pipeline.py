"""RSS -> wstępne weto -> deduplikacja -> ocena LLM -> feed.json (statyczny, dla apki)."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from . import feeds
from .filtering import veto

FEED_VERSION = 1
REJECT_MEMORY_DAYS = 30


def canonical_url(url: str) -> str:
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query) if not k.lower().startswith(("utm_", "fbclid", "gclid", "ref"))]
    return urlunsplit((p.scheme.lower(), p.netloc.lower().removeprefix("www."), p.path.rstrip("/"), urlencode(q), ""))


def item_id(url: str) -> str:
    return hashlib.sha1(canonical_url(url).encode()).hexdigest()[:12]


def _tokens(text: str) -> set[str]:
    return {w[:5] for w in re.findall(r"\w{3,}", text.lower())}


def is_duplicate(a: dict, b: dict, threshold: float = 0.55) -> bool:
    if canonical_url(a["url"]) == canonical_url(b["url"]):
        return True
    ta, tb = _tokens(a["title"]), _tokens(b["title"])
    if len(ta) < 3 or len(tb) < 3:
        return a["title"].strip().lower() == b["title"].strip().lower()
    return len(ta & tb) / len(ta | tb) >= threshold


def iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def collect_candidates(sources: list[dict], now: datetime, skip_ids: set[str], known: list[dict],
                       max_age_days: int = 14, max_candidates: int = 150,
                       fetcher: Callable[[str], bytes] = feeds.fetch, prefilter: bool = True) -> tuple[list[dict], dict]:
    """Zbiera nowych kandydatów. `skip_ids`: już opublikowane lub niedawno odrzucone. `known`: opublikowane (do deduplikacji)."""
    cutoff = now - timedelta(days=max_age_days)
    stats = {"pobrane": 0, "zbyt_stare": 0, "juz_ocenione": 0, "weto": 0, "duplikaty": 0, "bledy": [], "ponad_limit": 0}
    cands: list[dict] = []
    judged = list(known)  # także newsy już ocenione (opublikowane lub odrzucone) służą do deduplikacji
    for src in sources:
        if not src.get("enabled", True):
            continue
        try:
            raw = feeds.parse_feed(fetcher(src["url"]))
        except Exception as exc:  # noqa: BLE001 - jeden zepsuty feed nie zatrzymuje reszty
            stats["bledy"].append(f"{src['name']}: {type(exc).__name__}: {exc}")
            continue
        for r in raw:
            stats["pobrane"] += 1
            if not r.title or not r.link.startswith(("http://", "https://")):
                continue
            if r.published is None or r.published < cutoff or r.published > now + timedelta(days=1):
                stats["zbyt_stare"] += 1
                continue
            iid = item_id(r.link)
            if iid in skip_ids:
                stats["juz_ocenione"] += 1
                judged.append({"url": r.link, "title": r.title})
                continue
            if prefilter and veto(r.title, r.description):
                stats["weto"] += 1
                continue
            cands.append({"id": iid, "title": r.title, "description": r.description, "url": r.link,
                          "source": src["name"], "region": src.get("region", "world"), "lang": src.get("lang", "pl"),
                          "published": r.published, "trusted": bool(src.get("trusted"))})
    # zaufane źródła i nowsze najpierw; dedupe względem już opublikowanych i między sobą
    cands.sort(key=lambda c: (c["trusted"], c["published"]), reverse=True)
    kept: list[dict] = []
    for c in cands:
        if any(is_duplicate(c, k) for k in judged) or any(is_duplicate(c, k) for k in kept):
            stats["duplikaty"] += 1
        else:
            kept.append(c)
    if len(kept) > max_candidates:
        stats["ponad_limit"] = len(kept) - max_candidates  # koszt jest ograniczony; reszta wpadnie w kolejnym przebiegu
        kept = kept[:max_candidates]
    return kept, stats


def build_feed(previous: list[dict], new_items: list[dict], sources: list[dict], now: datetime,
               max_age_days: int = 14, cap: int = 300) -> dict:
    cutoff = iso_z(now - timedelta(days=max_age_days))
    ids = {i["id"] for i in new_items}
    keep = [o for o in previous if o.get("id") not in ids and o.get("published", "") >= cutoff]
    items = sorted(new_items + keep, key=lambda i: i["published"], reverse=True)[:cap]
    used = {i["source"] for i in items}
    return {"version": FEED_VERSION, "generated": iso_z(now),
            "sources": [{"name": s["name"], "url": s.get("home", "")} for s in sources
                        if s.get("enabled", True) and (s["name"] in used or not items)],
            "count": len(items), "items": items}


def run(sources: list[dict], now: datetime, judge, previous_feed: dict | None, state: dict | None, *,
        max_age_days: int = 14, max_candidates: int = 150, fetcher=feeds.fetch, prefilter: bool = True) -> tuple[dict, dict, dict]:
    """Zwraca (feed, nowy_stan, statystyki). `judge(cands) -> ({id: Judgment}, stats)`."""
    prev_items = (previous_feed or {}).get("items", [])
    rejected = dict((state or {}).get("rejected", {}))
    horizon = iso_z(now - timedelta(days=REJECT_MEMORY_DAYS))
    rejected = {k: v for k, v in rejected.items() if v >= horizon}
    skip = {i["id"] for i in prev_items} | set(rejected)
    cands, stats = collect_candidates(sources, now, skip, prev_items, max_age_days, max_candidates,
                                      fetcher, prefilter)
    verdicts, jstats = judge(cands) if cands else ({}, {"partie": 0, "bledy": [], "tokeny_wejscie": 0, "tokeny_wyjscie": 0})
    stats["llm"] = jstats
    new_items = []
    for c in cands:
        v = verdicts.get(c["id"])
        if v is None:
            continue  # brak oceny (błąd): spróbujemy ponownie następnym razem
        if not v.good:
            rejected[c["id"]] = iso_z(now)
            continue
        new_items.append({"id": c["id"], "title": v.title, "summary": v.summary, "url": c["url"],
                          "source": c["source"], "region": c["region"], "lang": c["lang"],
                          "published": iso_z(c["published"])})
    stats["przyjete"] = len(new_items)
    stats["odrzucone_przez_llm"] = sum(1 for c in cands if c["id"] in verdicts and not verdicts[c["id"]].good)
    feed = build_feed(prev_items, new_items, sources, now, max_age_days)
    return feed, {"version": 1, "rejected": rejected}, stats


def load_json(path: Path | None) -> dict | None:
    if path is None or not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
