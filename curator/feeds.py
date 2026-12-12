"""Pobieranie i parsowanie RSS 2.0 / Atom (tylko stdlib)."""
from __future__ import annotations

import html
import re
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

USER_AGENT = "DobreNewsyCurator/1.0 (+https://github.com/kptRobi/dobre-wiadomosci)"
MAX_BYTES = 5 * 1024 * 1024


@dataclass
class RawItem:
    title: str
    link: str
    description: str
    published: datetime | None


def fetch(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (file:// używane w testach)
        return resp.read(MAX_BYTES)


def strip_html(text: str) -> str:
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", text or "")
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _child_text(el: ET.Element, *names: str) -> str:
    for child in el:
        if _local(child.tag) in names and (child.text or "").strip():
            return child.text.strip()
    return ""


def parse_date(value: str) -> datetime | None:
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_feed(data: bytes) -> list[RawItem]:
    # ElementTree nie jest odporny na złośliwe encje (billion laughs): odrzucamy DTD.
    head = data[:4096].upper()
    if b"<!DOCTYPE" in head or b"<!ENTITY" in data[:65536].upper():
        raise ValueError("feed zawiera DTD/encje, odrzucono")
    root = ET.fromstring(data)
    items: list[RawItem] = []
    for el in root.iter():
        name = _local(el.tag)
        if name not in ("item", "entry"):
            continue
        link = _child_text(el, "link")
        if not link:  # Atom: <link href="..."/>
            for child in el:
                if _local(child.tag) == "link" and child.get("href"):
                    if child.get("rel", "alternate") == "alternate":
                        link = child.get("href", "")
                        break
        # Celowo bierzemy tylko krótki opis (description/summary), nie pełną treść.
        desc = _child_text(el, "description", "summary")
        items.append(RawItem(
            title=strip_html(_child_text(el, "title")),
            link=link.strip(),
            description=strip_html(desc),
            published=parse_date(_child_text(el, "pubDate", "published", "updated", "date")),
        ))
    return items
