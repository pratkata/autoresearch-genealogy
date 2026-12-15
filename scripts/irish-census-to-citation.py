#!/usr/bin/env python3
"""Convert normalized irish-census-mcp JSON records into 5-style scholarly citations
(EE 4th, CMOS 18th, NEHGR, NGSQ Rev. Dec 2025, TAG) or source-citation YAML frontmatter.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

STYLES = ("ee", "cmos", "nehgr", "ngsq", "tag")
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "citationStyles.json"


def load_rules(path: Path | None = None) -> dict[str, Any]:
    target = path or DATA_PATH
    with target.open("r", encoding="utf-8") as fh:
        return json.load(fh)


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


def _format_url(url_str: str, style: str, access_date: str = "", form: str = "first", rules: dict[str, Any] | None = None) -> str:
    rules = rules or load_rules()
    s = style.lower()
    u = (url_str or "").strip()
    if not u:
        return ""
    parsed = urlparse(u if "://" in u else f"https://{u}")
    host = parsed.netloc.lower()
    path = parsed.path or ""
    query = f"?{parsed.query}" if parsed.query else ""

    if s == "tag":
        return host.removeprefix("www.")
    if s == "ngsq":
        if host.startswith("www."):
            trimmed = f"{parsed.netloc}{path}{query}"
        else:
            trimmed = u if "://" in u else f"https://{host}{path}{query}"
        acc = format_date(access_date, "ngsq", "note", rules) if access_date else ""
        return f"{trimmed}, accessed {acc}" if acc and form == "first" else trimmed
    acc = format_date(access_date, s, "access" if s == "nehgr" else "note", rules) if access_date else ""
    if s in {"ee", "nehgr"} and acc:
        return f"({u} : accessed {acc})"
    if s == "cmos" and acc:
        return f"{u} (accessed {acc})"
    return u


def _ensure_ireland(place: str) -> str:
    cleaned = re.sub(r"\s+", " ", (place or "").strip()).strip(",")
    if not cleaned:
        return "Ireland"
    if "ireland" in cleaned.lower():
        return cleaned
    return f"{cleaned}, Ireland"


def _is_bmd(record: dict[str, Any]) -> bool:
    ref = str(record.get("ref") or "")
    return ref.startswith("bmd:") or "event" in record or "record_id" in record


def _short_key(record: dict[str, Any]) -> str:
    if record.get("citation_key"):
        return str(record["citation_key"]).strip()
    if _is_bmd(record):
        event = str(record.get("event") or "vital").title()
        parties = record.get("parties") or []
        who = " & ".join(str(p).strip() for p in parties[:2] if p) or str(record.get("name") or "Record")
        year = str(record.get("date") or record.get("date_raw") or "")[:4]
        return f"{event}, {who}" + (f" ({year})" if year else "")
    year = str(record.get("year") or record.get("census_year") or "").strip()
    place = _ensure_ireland(str(record.get("place") or ""))
    county = place.split(",")[-2].strip() if len(place.split(",")) >= 2 else "Ireland"
    name = str(record.get("name") or "Household").strip()
    return f"{year} Census of Ireland, {county} ({name})".strip()


def format_census_record(
    record: dict[str, Any],
    style: str,
    access_date: str = "",
    form: str = "first",
    rules: dict[str, Any] | None = None,
) -> str:
    rules = rules or load_rules()
    s = style.lower()
    f = "subsequent" if form.lower() == "short" else form.lower()
    year = str(record.get("year") or record.get("census_year") or "1911").strip()
    ref = str(record.get("ref") or "").strip()
    name = str(record.get("name") or "").strip()
    age = record.get("age")
    place = _ensure_ireland(str(record.get("place") or ""))
    hh = str(record.get("household_key") or "").strip()
    raw_url = str(record.get("scan_url") or record.get("url") or "").strip()
    if not raw_url:
        raw_url = "https://nationalarchives.ie/collections/search-the-census/"
    short_key = _short_key(record)

    corpus = (
        f"{year} Census of Ireland (Pre-Famine Fragment)"
        if year in {"1821", "1831", "1841", "1851"} or ":c19-" in ref
        else f"{year} Census of Ireland"
    )
    person_desc = name + (f", age {age}" if age is not None else "")
    loc_bits = [b for b in (place, person_desc, f"ref. {ref}" if ref else "", f"household {hh}" if hh else "") if b]
    loc_str = ", ".join(loc_bits)

    if s == "cmos" and f == "bibliography":
        return f"National Archives of Ireland. {corpus}. Dublin. Digital images. {raw_url}."

    if f == "key" and s == "nehgr":
        first_note = format_census_record(record, "nehgr", access_date, "first", rules)
        expanded = re.sub(r"\s*\[hereafter\s+[^\]]+\]\.?", "", first_note).strip().rstrip(".")
        return f"{short_key} — {expanded}."

    if f != "first":
        if s == "nehgr":
            return f"{short_key}, ref. {ref}." if ref else f"{short_key}."
        return f"{year} Census of Ireland, {place}, {name or 'household'}."

    web = _format_url(raw_url, s, access_date, "first", rules)
    if s == "ee":
        return f"{corpus}, {loc_str}; digital image, National Archives of Ireland {web}; citing National Archives of Ireland, Dublin."
    if s == "cmos":
        return f"{corpus}, {loc_str}, National Archives of Ireland, Dublin, {web}."
    if s == "nehgr":
        return f"{corpus}, {loc_str}, National Archives of Ireland {web} [hereafter {short_key}]."
    if s == "ngsq":
        # Non-U.S. places remain spelled out in full in both first and subsequent NGSQ citations.
        return f"{corpus}, {loc_str}; imaged by National Archives of Ireland, Dublin, {web}."
    if s == "tag":
        return f"{corpus}, {loc_str}; digital image in Census of Ireland at {web}."
    raise ValueError(f"Unsupported style: {style}")


def format_bmd_record(
    record: dict[str, Any],
    style: str,
    access_date: str = "",
    form: str = "first",
    rules: dict[str, Any] | None = None,
) -> str:
    rules = rules or load_rules()
    s = style.lower()
    f = "subsequent" if form.lower() == "short" else form.lower()
    ref = str(record.get("ref") or "").strip()
    rid = str(record.get("record_id") or (ref[4:] if ref.startswith("bmd:") else ref)).strip()
    event = str(record.get("event") or "record").strip().lower()
    src_kind = str(record.get("source") or "civil").strip().lower()
    parties = [str(p).strip() for p in (record.get("parties") or []) if p]
    if event == "marriage" and len(parties) >= 2:
        who = f"{parties[0]}–{parties[1]}" if s == "ngsq" else f"{parties[0]} and {parties[1]}"
    else:
        who = ", ".join(parties) if parties else str(record.get("name") or "Subject")

    meta = record.get("meta") or {}
    area = str(meta.get("SR District/Reg Area") or meta.get("Parish/District") or meta.get("Area") or "").strip()
    group_id = str(meta.get("Group Registration ID") or "").strip()
    date_iso_or_raw = str(record.get("date") or record.get("date_raw") or "").strip()
    date_fmt = format_date(date_iso_or_raw, s, "note", rules) if date_iso_or_raw else ""

    raw_url = str(record.get("image_url") or record.get("url") or "").strip()
    if not raw_url:
        raw_url = f"https://www.irishgenealogy.ie/view/?record_id={rid}" if rid else "https://www.irishgenealogy.ie"

    place = _ensure_ireland(area)
    src_label = (
        "Ireland, General Register Office"
        if src_kind == "civil"
        else "Ireland, Catholic/Church Parish Register"
    )
    short_key = _short_key(record)
    id_part = f"Group Registration ID {group_id}" if group_id else (f"record ID {rid}" if rid else "")
    desc_bits = [b for b in (src_label, f"{event} entry ({date_fmt})" if date_fmt else f"{event} entry", who, place, id_part) if b]
    desc_str = ", ".join(desc_bits)

    if s == "cmos" and f == "bibliography":
        repo = "General Register Office, Dublin" if src_kind == "civil" else "Irish Genealogy Church Records"
        return f"{repo}. Irish Civil and Church Vital Records. Digital images. IrishGenealogy.ie. {raw_url}."

    if f == "key" and s == "nehgr":
        first_note = format_bmd_record(record, "nehgr", access_date, "first", rules)
        expanded = re.sub(r"\s*\[hereafter\s+[^\]]+\]\.?", "", first_note).strip().rstrip(".")
        return f"{short_key} — {expanded}."

    if f != "first":
        if s == "nehgr":
            return f"{short_key}" + (f", {id_part}" if id_part and id_part not in short_key else "") + "."
        return f"{src_label}, {event} of {who}, {place}" + (f", {id_part}" if id_part else "") + "."

    web = _format_url(raw_url, s, access_date, "first", rules)
    orig_repo = "General Register Office, Dublin" if src_kind == "civil" else "parish register custody, Dublin archive surrogate"
    if s == "ee":
        return f"{desc_str}; digital image, IrishGenealogy.ie {web}; citing {orig_repo}."
    if s == "cmos":
        return f"{desc_str}, IrishGenealogy.ie, {web}."
    if s == "nehgr":
        return f"{desc_str}, IrishGenealogy.ie {web} [hereafter {short_key}]."
    if s == "ngsq":
        return f"{desc_str}, {orig_repo}; imaged at IrishGenealogy.ie, {web}."
    if s == "tag":
        cat = "Civil Records" if src_kind == "civil" else "Church Records"
        return f"{desc_str}; digital image in {cat}, at {web}."
    raise ValueError(f"Unsupported style: {style}")


def format_record(
    record: dict[str, Any],
    style: str,
    access_date: str = "",
    form: str = "first",
    rules: dict[str, Any] | None = None,
) -> str:
    if _is_bmd(record):
        return format_bmd_record(record, style, access_date, form, rules)
    return format_census_record(record, style, access_date, form, rules)


def render_frontmatter(record: dict[str, Any], access_date: str = "", rules: dict[str, Any] | None = None) -> str:
    rules = rules or load_rules()
    is_bmd = _is_bmd(record)
    short_key = _short_key(record)
    ee_note = format_record(record, "ee", access_date, "first", rules)
    if is_bmd:
        rid = str(record.get("record_id") or "")
        url = str(record.get("image_url") or record.get("url") or (f"https://www.irishgenealogy.ie/view/?record_id={rid}" if rid else "https://www.irishgenealogy.ie"))
        rec_class = "church" if record.get("source") == "church" else "vital"
        ev_date = str(record.get("date") or record.get("date_raw") or "")
        subject = " and ".join(str(p) for p in (record.get("parties") or []))
    else:
        url = str(record.get("scan_url") or record.get("url") or "https://nationalarchives.ie/collections/search-the-census/")
        rec_class = "census"
        ev_date = str(record.get("year") or "")
        subject = str(record.get("name") or "")

    lines = [
        "---",
        "type: source-citation",
        f'created: "{date.today().isoformat()}"',
        "tags: [genealogy, source, citation, ireland]",
        f'citation_key: "{short_key}"',
        f'citation_short: "{format_record(record, "nehgr", access_date, "subsequent", rules)}"',
        f"record_class: {rec_class}",
        "source_type: derivative",
        "country: Ireland",
        f'event_date: "{ev_date}"',
        f'subject: "{subject}"',
        f'url: "{url}"',
        f'access_date: "{access_date}"',
        f'citation: "{ee_note.replace(chr(34), chr(39))}"',
        "is_ai_draft: true",
        "human_verified: false",
        "---",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Format irish-census-mcp records into EE, CMOS, NEHGR, NGSQ, and TAG citations.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", type=Path, help="JSON file containing a normalized census or BMD record from irish-census-mcp.")
    src.add_argument("--stdin", action="store_true", help="Read record JSON from stdin.")
    parser.add_argument("--style", default="all", choices=[*STYLES, "all"], help="Target style (default: all).")
    parser.add_argument("--access-date", default="", help="Access date YYYY-MM-DD (default: omitted or empty).")
    parser.add_argument("--frontmatter", action="store_true", help="Emit Obsidian type: source-citation YAML frontmatter.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON output.")
    args = parser.parse_args(argv)

    raw_text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
    record = json.loads(raw_text)
    if not isinstance(record, dict):
        raise ValueError("Expected a single JSON object record.")

    rules = load_rules()
    if args.frontmatter:
        print(render_frontmatter(record, args.access_date, rules))
        return 0

    styles = list(STYLES) if args.style == "all" else [args.style]
    rendered: dict[str, dict[str, str]] = {}
    for s in styles:
        entry = {
            "first": format_record(record, s, args.access_date, "first", rules),
            "subsequent": format_record(record, s, args.access_date, "subsequent", rules),
        }
        if s == "nehgr":
            entry["key"] = format_record(record, s, args.access_date, "key", rules)
        elif s == "cmos":
            entry["bibliography"] = format_record(record, s, args.access_date, "bibliography", rules)
        rendered[s] = entry

    if args.as_json:
        print(json.dumps(rendered, indent=2, ensure_ascii=False))
    else:
        for s, forms in rendered.items():
            print(f"=== {s.upper()} ===")
            for k, v in forms.items():
                print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
