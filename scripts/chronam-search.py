#!/usr/bin/env python3
"""Official loc.gov Chronicling America JSON API client and 5-style citation formatter.

Replaces brittle legacy HTML scrapers with the Library of Congress JSON endpoint
(https://www.loc.gov/collections/chronicling-america/?fo=json).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

BASE_ENDPOINT = "https://www.loc.gov/collections/chronicling-america/"
STYLES = ("ee", "cmos", "nehgr", "ngsq", "tag")
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "citationStyles.json"


def load_rules(path: Path | None = None) -> dict[str, Any]:
    target = path or DATA_PATH
    with target.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _find_state(state_raw: str, rules: dict[str, Any]) -> dict[str, Any] | None:
    if not state_raw:
        return None
    cleaned = re.sub(r"\s+", " ", state_raw.strip()).rstrip(".")
    upper = cleaned.upper()
    states = rules.get("state_abbreviations", {})
    if upper in states:
        return states[upper]
    low = cleaned.lower()
    for entry in states.values():
        if low in (
            entry["full"].lower(),
            entry["traditional"].lower(),
            entry["traditional"].rstrip(".").lower(),
        ):
            return entry
    return None


def format_date(date_str: str, style: str, context: str = "note", rules: dict[str, Any] | None = None) -> str:
    if not date_str:
        return ""
    rules = rules or load_rules()
    raw = str(date_str).strip()
    m = re.match(r"^(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?$", raw)
    if not m:
        return raw
    year = int(m.group(1))
    month = int(m.group(2)) if m.group(2) else None
    day = int(m.group(3)) if m.group(3) else None
    if month is None:
        return str(year)
    m_info = rules["month_abbreviations"].get(str(month))
    if not m_info:
        return raw
    s = style.lower()
    if s == "ngsq":
        lbl = m_info["full"] if context in {"prose", "court_term"} else m_info["ngsq_note"]
        return f"{day} {lbl} {year}" if day else f"{lbl} {year}"
    if s == "nehgr":
        lbl = m_info["full"] if context in {"prose", "access"} else m_info["nehgr_note"]
        return f"{day} {lbl} {year}" if day else f"{lbl} {year}"
    if s == "tag":
        lbl = m_info["full"] if context == "prose" else m_info["cmos_ee_note"]
        return f"{day} {lbl} {year}" if day else f"{lbl} {year}"
    if s == "cmos":
        return f"{m_info['full']} {day}, {year}" if day else f"{m_info['full']} {year}"
    return f"{day} {m_info['full']} {year}" if day else f"{m_info['full']} {year}"


def format_state(state_raw: str, style: str, rules: dict[str, Any] | None = None, form: str = "first") -> str:
    rules = rules or load_rules()
    entry = _find_state(state_raw, rules)
    if not entry:
        return state_raw
    s = style.lower()
    if s == "nehgr":
        return entry["full"] if entry["spelled_out_5letter"] else entry["traditional"]
    if s in {"ngsq", "tag"}:
        return entry["traditional"]
    return entry["full"] if form == "first" else entry["traditional"]


def build_query_url(
    query: str,
    state: str = "",
    date_start: str | int = "",
    date_end: str | int = "",
    per_page: int = 20,
) -> str:
    """Build a valid Library of Congress Chronicling America JSON API query URL."""
    params: list[tuple[str, str]] = [("fo", "json")]
    if query.strip():
        params.append(("q", query.strip()))
    if str(state).strip():
        params.append(("fa", f"location_state:{str(state).strip().lower()}"))
    ds = str(date_start).strip()
    de = str(date_end).strip()
    if ds or de:
        params.append(("dates", f"{ds or '1756'}/{de or '1963'}"))
    if per_page > 0:
        params.append(("c", str(per_page)))
    return f"{BASE_ENDPOINT}?{urlencode(params)}"


def _first_str(val: Any) -> str:
    if isinstance(val, list):
        return str(val[0]).strip() if val else ""
    return str(val or "").strip()


def parse_loc_response(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract compact normalized hits from a loc.gov Chronicling America JSON response."""
    items = payload.get("results") or []
    hits: list[dict[str, Any]] = []
    for raw in items:
        if not isinstance(raw, dict):
            continue
        paper = _first_str(raw.get("partof_title")) or _first_str(raw.get("title"))
        paper = re.sub(r"\s*\(\[.*?\]\).*$", "", paper).strip()
        hits.append(
            {
                "id": _first_str(raw.get("id")),
                "title": _first_str(raw.get("title")),
                "paper": paper or "Chronicling America Newspaper",
                "date": _first_str(raw.get("date")),
                "location_city": _first_str(raw.get("location_city")),
                "location_state": _first_str(raw.get("location_state")),
                "url": _first_str(raw.get("url") or raw.get("id")),
                "page": _first_str(raw.get("page")),
                "subject": _first_str(raw.get("subject_person") or raw.get("subject")),
            }
        )
    return hits


def _format_url(url_str: str, style: str, access_date: str = "", form: str = "first", rules: dict[str, Any] | None = None) -> str:
    rules = rules or load_rules()
    s = style.lower()
    u = (url_str or "").strip() or "https://www.loc.gov/collections/chronicling-america/"
    parsed = urlparse(u if "://" in u else f"https://{u}")
    host = parsed.netloc.lower()
    path = parsed.path or ""

    if s == "tag":
        return host.removeprefix("www.")
    if s == "ngsq":
        trimmed = f"{parsed.netloc}{path}" if host.startswith("www.") else (u if "://" in u else f"https://{host}{path}")
        acc = format_date(access_date, "ngsq", "note", rules) if access_date else ""
        return f"{trimmed}, accessed {acc}" if acc and form == "first" else trimmed
    acc = format_date(access_date, s, "access" if s == "nehgr" else "note", rules) if access_date else ""
    if s in {"ee", "nehgr"} and acc:
        return f"({u} : accessed {acc})"
    if s == "cmos" and acc:
        return f"{u} (accessed {acc})"
    return u


def format_newspaper_citation(
    hit: dict[str, Any],
    style: str,
    access_date: str = "",
    form: str = "first",
    rules: dict[str, Any] | None = None,
) -> str:
    rules = rules or load_rules()
    s = style.lower()
    f = "subsequent" if form.lower() == "short" else form.lower()

    paper = str(hit.get("paper") or hit.get("title") or "Newspaper").strip()
    city = str(hit.get("location_city") or "").strip().title()
    state_raw = str(hit.get("location_state") or "").strip()
    state_fmt = format_state(state_raw, s, rules, form=f) if state_raw else ""
    place = ", ".join(p for p in (city, state_fmt) if p)
    pub_date = str(hit.get("date") or "").strip()
    pub_fmt = format_date(pub_date, s, "note", rules) if pub_date else ""
    page = str(hit.get("page") or "").strip()
    item_note = str(hit.get("subject") or hit.get("article_title") or hit.get("title") or "").strip()
    url = str(hit.get("url") or hit.get("id") or "https://www.loc.gov/collections/chronicling-america/").strip()

    short_key = f"{paper} ({city + ', ' if city else ''}{format_state(state_raw, 'nehgr', rules, 'subsequent')}), {pub_date or 'n.d.'}".replace(" ()", "")

    if s == "cmos" and f == "bibliography":
        return f"{paper} ({place}). Digitized images. Library of Congress, Chronicling America. {url}."

    if f == "key" and s == "nehgr":
        first_note = format_newspaper_citation(hit, "nehgr", access_date, "first", rules)
        expanded = re.sub(r"\s*\[hereafter\s+[^\]]+\]\.?", "", first_note).strip().rstrip(".")
        return f"{short_key} — {expanded}."

    if f != "first":
        if s == "nehgr":
            return f"{short_key}{', p. ' + page if page else ''}."
        parts = [f"{paper} ({place})" if place else paper, pub_fmt]
        if page:
            parts.append(f"p. {page}")
        if item_note:
            parts.append(item_note)
        return ", ".join(p for p in parts if p) + "."

    header = f"{paper} ({place})" if place else paper
    core_bits = [header, pub_fmt]
    if page:
        core_bits.append(f"p. {page}")
    if item_note and item_note != paper:
        core_bits.append(item_note)
    core = ", ".join(b for b in core_bits if b)
    web = _format_url(url, s, access_date, "first", rules)

    if s == "ee":
        return f"{core}; digital image, Chronicling America {web}."
    if s == "cmos":
        return f"{core}, Chronicling America, Library of Congress, {web}."
    if s == "nehgr":
        return f"{core}, Chronicling America {web} [hereafter {short_key}]."
    if s == "ngsq":
        return f"{core}; imaged in Chronicling America, {web}."
    if s == "tag":
        return f"{core}; digital image in Chronicling America at {web}."
    raise ValueError(f"Unsupported style: {style}")


def fetch_loc_json(url: str, timeout: int = 20) -> dict[str, Any]:
    req = Request(url, headers={"User-Agent": "autoresearch-genealogy/1.0 (+https://www.loc.gov)"})
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Search Library of Congress Chronicling America JSON API and format citations.")
    parser.add_argument("--query", default="", help="Search terms.")
    parser.add_argument("--state", default="", help="Filter by U.S. state name (e.g., Massachusetts).")
    parser.add_argument("--start-year", default="", help="Start year (YYYY).")
    parser.add_argument("--end-year", default="", help="End year (YYYY).")
    parser.add_argument("--limit", type=int, default=10, help="Result count (default: 10).")
    parser.add_argument("--style", default="all", choices=[*STYLES, "all"], help="Citation style (default: all).")
    parser.add_argument("--access-date", default="", help="Access date YYYY-MM-DD.")
    parser.add_argument("--dry-run", action="store_true", help="Print query URL offline without making a network request.")
    parser.add_argument("--from-json", type=Path, help="Parse a saved loc.gov JSON response file offline.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON output.")
    args = parser.parse_args(argv)

    query_url = build_query_url(args.query, args.state, args.start_year, args.end_year, args.limit)
    if args.dry_run:
        out = {"query_url": query_url, "dry_run": True}
        print(json.dumps(out, indent=2) if args.as_json else query_url)
        return 0

    if args.from_json:
        payload = json.loads(args.from_json.read_text(encoding="utf-8"))
    else:
        if not args.query.strip():
            parser.error("--query is required when fetching live from loc.gov.")
        payload = fetch_loc_json(query_url)

    rules = load_rules()
    hits = parse_loc_response(payload)
    styles = list(STYLES) if args.style == "all" else [args.style]

    formatted_hits = []
    for hit in hits:
        cit_map = {s: format_newspaper_citation(hit, s, args.access_date, "first", rules) for s in styles}
        formatted_hits.append({"hit": hit, "citations": cit_map})

    if args.as_json:
        print(json.dumps({"query_url": query_url, "count": len(formatted_hits), "results": formatted_hits}, indent=2, ensure_ascii=False))
    else:
        for idx, item in enumerate(formatted_hits, 1):
            h = item["hit"]
            print(f"[{idx}] {h['paper']} ({h['location_city']}, {h['location_state']}) — {h['date']}")
            for s, text in item["citations"].items():
                print(f"  {s.upper()}: {text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
