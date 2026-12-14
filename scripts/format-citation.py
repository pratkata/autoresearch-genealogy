#!/usr/bin/env python3
"""Stdlib-only scholarly genealogy citation formatter and auditor.

Supports Evidence Explained (4th ed.), Chicago Manual of Style (18th ed.),
NEHGR (American Ancestors Sample Editorial Stylesheet), NGSQ (Rev. Dec 2025),
and The American Genealogist (TAG).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

STYLES = ("ee", "cmos", "nehgr", "ngsq", "tag")
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "citationStyles.json"

MONTH_NAMES_TO_NUM = {
    "january": 1,
    "jan": 1,
    "february": 2,
    "feb": 2,
    "march": 3,
    "mar": 3,
    "april": 4,
    "apr": 4,
    "may": 5,
    "june": 6,
    "jun": 6,
    "july": 7,
    "jul": 7,
    "august": 8,
    "aug": 8,
    "september": 9,
    "sept": 9,
    "sep": 9,
    "october": 10,
    "oct": 10,
    "november": 11,
    "nov": 11,
    "december": 12,
    "dec": 12,
}

US_COUNTRY_ALIASES = {"", "us", "u.s.", "usa", "united states", "united states of america"}

USPS_CODES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "HI",
    "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN",
    "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH",
    "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA",
    "WV", "WI", "WY",
}


def load_rules(path: Path | None = None) -> dict[str, Any]:
    target = path or DATA_PATH
    with target.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _strip_yaml_value(raw: str) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if val.startswith('"') or val.startswith("'"):
        quote = val[0]
        end = val.find(quote, 1)
        if end != -1:
            return val[1:end]
        return val.strip(quote)
    if "#" in val:
        val = val.split("#", 1)[0].strip()
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_strip_yaml_value(part) for part in inner.split(",")]
    lower = val.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    return val


def parse_frontmatter(text: str) -> dict[str, Any]:
    """Parse YAML frontmatter or simple key: value metadata without external deps."""
    lines = text.splitlines()
    data: dict[str, Any] = {}

    if lines and lines[0].strip() == "---":
        fm_lines: list[str] = []
        for line in lines[1:]:
            if line.strip() == "---":
                break
            fm_lines.append(line)
        lines_to_parse = fm_lines
    else:
        stripped = text.strip()
        if stripped.startswith("{") and stripped.endswith("}"):
            loaded = json.loads(stripped)
            if isinstance(loaded, dict):
                return loaded
        lines_to_parse = lines

    current_list_key: str | None = None
    for raw_line in lines_to_parse:
        if not raw_line.strip() or raw_line.strip().startswith("#"):
            continue
        if re.match(r"^\s*-\s+", raw_line) and current_list_key:
            item = re.sub(r"^\s*-\s+", "", raw_line)
            existing = data.setdefault(current_list_key, [])
            if isinstance(existing, list):
                existing.append(_strip_yaml_value(item))
            continue
        if ":" not in raw_line or raw_line.startswith(" ") or raw_line.startswith("\t"):
            continue
        key, raw_val = raw_line.split(":", 1)
        key = key.strip()
        val_stripped = raw_val.strip()
        if not val_stripped:
            data[key] = ""
            current_list_key = key
        else:
            current_list_key = None
            data[key] = _strip_yaml_value(val_stripped)
    return data


def _find_state_entry(state_raw: str, rules: dict[str, Any]) -> dict[str, Any] | None:
    if not state_raw:
        return None
    cleaned = re.sub(r"\s+", " ", state_raw.strip())
    upper = cleaned.rstrip(".").upper()
    states = rules.get("state_abbreviations", {})
    if upper in states:
        return states[upper]
    norm = cleaned.lower()
    for entry in states.values():
        if norm in (
            entry["full"].lower(),
            entry["traditional"].lower(),
            entry["traditional"].rstrip(".").lower(),
        ):
            return entry
    return None


def format_date(date_str: str, style: str, context: str = "note", rules: dict[str, Any] | None = None) -> str:
    """Format ISO YYYY-MM-DD (or YYYY-MM / YYYY) dates according to style rules."""
    if not date_str:
        return ""
    rules = rules or load_rules()
    style = style.lower()
    raw = str(date_str).strip()

    # Preserve Old Style / New Style double dates (e.g., 1714/5 or 1714[/5])
    if "/" in raw and re.search(r"\d{4}\[?/\d", raw):
        return raw

    year = month = day = None
    m_iso = re.match(r"^(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?$", raw)
    if m_iso:
        year = int(m_iso.group(1))
        month = int(m_iso.group(2)) if m_iso.group(2) else None
        day = int(m_iso.group(3)) if m_iso.group(3) else None
    else:
        m_dmy = re.match(r"^(\d{1,2})\s+([A-Za-z.]+)\s+(\d{4})$", raw)
        if m_dmy:
            day = int(m_dmy.group(1))
            month = MONTH_NAMES_TO_NUM.get(m_dmy.group(2).rstrip(".").lower())
            year = int(m_dmy.group(3))
        else:
            m_mdy = re.match(r"^([A-Za-z.]+)\s+(\d{1,2}),\s*(\d{4})$", raw)
            if m_mdy:
                month = MONTH_NAMES_TO_NUM.get(m_mdy.group(1).rstrip(".").lower())
                day = int(m_mdy.group(2))
                year = int(m_mdy.group(3))

    if year is None:
        return raw
    if month is None:
        return str(year)

    m_info = rules["month_abbreviations"].get(str(month))
    if not m_info:
        return raw

    if style == "ngsq":
        month_label = m_info["full"] if context in {"prose", "court_term"} else m_info["ngsq_note"]
        return f"{day} {month_label} {year}" if day else f"{month_label} {year}"

    if style == "nehgr":
        month_label = m_info["full"] if context in {"prose", "access"} else m_info["nehgr_note"]
        return f"{day} {month_label} {year}" if day else f"{month_label} {year}"

    if style == "tag":
        month_label = m_info["full"] if context == "prose" else m_info["cmos_ee_note"]
        return f"{day} {month_label} {year}" if day else f"{month_label} {year}"

    if style == "cmos":
        month_label = m_info["full"]
        return f"{month_label} {day}, {year}" if day else f"{month_label} {year}"

    # ee default
    month_label = m_info["full"]
    return f"{day} {month_label} {year}" if day else f"{month_label} {year}"


def format_place(
    place: dict[str, Any] | str,
    style: str,
    form: str = "first",
    rules: dict[str, Any] | None = None,
) -> str:
    """Format U.S. vs non-U.S. jurisdictional hierarchies per style rules."""
    rules = rules or load_rules()
    style = style.lower()
    form = form.lower()

    if isinstance(place, str):
        parts = [p.strip() for p in place.split(",") if p.strip()]
        if not parts:
            return ""
        # Heuristic: treat last part as country unless it resolves to a U.S. state.
        if _find_state_entry(parts[-1], rules):
            state = parts[-1]
            country = ""
            prefix = parts[:-1]
        elif len(parts) >= 2 and _find_state_entry(parts[-2], rules):
            state = parts[-2]
            country = parts[-1]
            prefix = parts[:-2]
        else:
            return ", ".join(parts)
        town = prefix[0] if len(prefix) >= 2 else ""
        county = prefix[-1] if prefix else ""
        if town and "county" in town.lower() and not county:
            county, town = town, ""
        meta = {"town": town, "county": county, "state": state, "country": country}
    else:
        meta = dict(place)

    town = str(meta.get("town", "") or "").strip()
    county = str(meta.get("county", "") or "").strip()
    state_raw = str(meta.get("state", "") or "").strip()
    country = str(meta.get("country", "") or "").strip()

    is_non_us = country.lower() not in US_COUNTRY_ALIASES

    # Non-U.S. places: NGSQ spells out in full in both first and subsequent citations;
    # other styles also preserve full non-U.S. jurisdictions cleanly.
    if is_non_us:
        out_parts = [p for p in (town, county, state_raw, country) if p]
        return ", ".join(out_parts)

    state_entry = _find_state_entry(state_raw, rules)
    if state_entry:
        if style == "nehgr":
            state_fmt = state_entry["full"] if state_entry["spelled_out_5letter"] else state_entry["traditional"]
        elif style in {"ngsq", "tag"}:
            state_fmt = state_entry["traditional"]
        elif style in {"ee", "cmos"}:
            state_fmt = state_entry["full"] if form == "first" else state_entry["traditional"]
        else:
            state_fmt = state_entry["traditional"]
    else:
        state_fmt = state_raw

    county_fmt = county
    if county_fmt:
        if style in {"ngsq", "nehgr", "tag"} or (style in {"ee", "cmos"} and form != "first"):
            county_fmt = re.sub(r"\bCounty\b", "Co.", county_fmt)

    out_parts = [p for p in (town, county_fmt, state_fmt) if p]
    return ", ".join(out_parts)


def format_url(
    url: str,
    style: str,
    provider: str = "",
    access_date: str = "",
    form: str = "first",
    ign: str = "",
    rules: dict[str, Any] | None = None,
) -> str:
    """Format URL / repository web reference per style policy."""
    rules = rules or load_rules()
    style = style.lower()
    form = form.lower()
    provider_l = (provider or "").strip().lower()
    url_s = (url or "").strip()

    if style == "ngsq" and ign and ("familysearch" in provider_l or "familysearch.org" in url_s.lower()):
        acc = format_date(access_date, "ngsq", context="note", rules=rules) if access_date else ""
        if form == "first":
            base = f"FamilySearch, Image Group Number (IGN) {ign}"
            return f"{base}, accessed {acc}" if acc else base
        return f"IGN {ign}"

    if not url_s:
        return ""

    parsed = urlparse(url_s if "://" in url_s else f"https://{url_s}")
    host = parsed.netloc.lower()
    path = parsed.path or ""

    if style == "tag":
        root = host[4:] if host.startswith("www.") else host
        return root

    if style == "ngsq":
        if host.startswith("www."):
            trimmed = f"{parsed.netloc}{path}"
            if parsed.query:
                trimmed = f"{trimmed}?{parsed.query}"
        else:
            trimmed = url_s if url_s.startswith(("http://", "https://")) else f"https://{host}{path}"
        acc = format_date(access_date, "ngsq", context="note", rules=rules) if access_date else ""
        return f"{trimmed}, accessed {acc}" if acc and form == "first" else trimmed

    # ee, nehgr, cmos
    acc_ctx = "access" if style == "nehgr" else "note"
    acc = format_date(access_date, style, context=acc_ctx, rules=rules) if access_date else ""
    if style in {"ee", "nehgr"} and acc:
        return f"({url_s} : accessed {acc})"
    if style == "cmos" and acc:
        return f"{url_s} (accessed {acc})"
    return url_s


def _clean_sentence(text: str) -> str:
    out = re.sub(r"\s+", " ", text).strip()
    out = re.sub(r",\s*,", ",", out)
    out = re.sub(r"\.\.+", ".", out)
    if out and not out.endswith((".", "]", ")")):
        out += "."
    elif out.endswith("]"):
        out += "."
    return out


def _short_key_from_meta(meta: dict[str, Any], style: str) -> str:
    if meta.get("citation_key"):
        return str(meta["citation_key"]).strip()
    if meta.get("citation_short"):
        return str(meta["citation_short"]).strip().rstrip(".")
    year = str(meta.get("record_year") or (str(meta.get("event_date", ""))[:4])).strip()
    record_title = str(meta.get("record_title") or "").strip()
    author = str(meta.get("author") or "").strip()
    if author and record_title:
        surname = author.split()[-1]
        return f'{surname}, "{record_title}"'
    place = format_place(meta, style, form="subsequent")
    bits = [b for b in (year, record_title or str(meta.get("record_class") or "").title(), place) if b]
    return ", ".join(bits) if bits else "Cited Source"


def format_nehgr_key(meta: dict[str, Any], rules: dict[str, Any] | None = None) -> str:
    """Render an alphabetical Key to Short Citations entry for NEHGR."""
    rules = rules or load_rules()
    short_key = _short_key_from_meta(meta, "nehgr")
    full_note = format_citation(meta, "nehgr", form="first", rules=rules)
    full_no_hereafter = re.sub(r"\s*\[hereafter\s+[^\]]+\]\.?", "", full_note).strip().rstrip(".")
    return f"{short_key} — {full_no_hereafter}."


def _format_census(meta: dict[str, Any], style: str, form: str, rules: dict[str, Any]) -> str:
    year = str(meta.get("record_year") or (str(meta.get("event_date", ""))[:4])).strip() or "1880"
    town = str(meta.get("town") or "").strip()
    county = str(meta.get("county") or "").strip()
    state = str(meta.get("state") or "").strip()
    country = str(meta.get("country") or "").strip()
    ed = str(meta.get("ed") or "").strip()
    page = str(meta.get("page") or "").strip()
    dwelling = str(meta.get("dwelling") or "").strip()
    family = str(meta.get("family") or "").strip()
    subject = str(meta.get("subject") or meta.get("household") or "").strip()
    provider = str(meta.get("provider") or "FamilySearch").strip()
    collection = str(meta.get("collection_title") or f"United States Census, {year}").strip()
    url = str(meta.get("url") or "").strip()
    access_date = str(meta.get("access_date") or "").strip()
    ign = str(meta.get("ign") or "").strip()
    microfilm = str(meta.get("microfilm") or "").strip()
    roll = str(meta.get("roll") or "").strip()

    county_state = format_place({"county": county, "state": state, "country": country}, style, form=form, rules=rules)
    full_place = format_place({"town": town, "county": county, "state": state, "country": country}, style, form=form, rules=rules)
    short_key = _short_key_from_meta(meta, style)
    hh_label = f"{subject} household" if subject and "household" not in subject.lower() else subject

    if style == "cmos" and form == "bibliography":
        parts = [f"U.S. Bureau of the Census. Census of the United States, {year}: {format_place({'county': county, 'state': state}, 'ee', 'first', rules)}."]
        if microfilm:
            parts.append(f"NARA microfilm {microfilm}" + (f", roll {roll}." if roll else "."))
        if provider:
            parts.append(f"Digital images. {provider}.")
        if url:
            parts.append(f"{url}.")
        return " ".join(parts)

    if form != "first":
        if style == "nehgr":
            loc = f", p. {page}" if page else ""
            return _clean_sentence(f"{short_key}{loc}")
        if style == "ngsq":
            bits = [f"{year} U.S. census", full_place]
            if ed:
                bits.append(f"ED {ed}")
            if page:
                bits.append(f"p. {page}")
            if dwelling:
                bits.append(f"dwell. {dwelling}")
            if family:
                bits.append(f"fam. {family}")
            if hh_label:
                bits.append(hh_label)
            if ign and "familysearch" in provider.lower():
                bits.append(f"IGN {ign}")
            return _clean_sentence(", ".join(b for b in bits if b))
        if style == "ee":
            bits = [f"{year} U.S. census", full_place, "pop. sch."]
            if ed:
                bits.append(f"ED {ed}")
            if page:
                bits.append(f"p. {page}")
            if dwelling:
                bits.append(f"dwell. {dwelling}")
            if family:
                bits.append(f"fam. {family}")
            if hh_label:
                bits.append(hh_label)
            return _clean_sentence(", ".join(b for b in bits if b))
        bits = [f"{year} U.S. Census" if style == "cmos" else f"{year} U.S. census", full_place]
        if page:
            bits.append(f"p. {page}")
        if hh_label:
            bits.append(hh_label)
        return _clean_sentence(", ".join(b for b in bits if b))

    # First citation
    if style == "ee":
        core = [f"{year} U.S. census", county_state, "population schedule"]
        if town:
            core.append(f"town of {town}")
        if ed:
            core.append(f"enumeration district (ED) {ed}")
        if page:
            core.append(f"p. {page}")
        if dwelling:
            core.append(f"dwelling {dwelling}")
        if family:
            core.append(f"family {family}")
        if hh_label:
            core.append(hh_label)
        web = format_url(url, "ee", provider, access_date, "first", ign, rules)
        img_layer = f"digital image, {provider} {web}".strip() if web else f"digital image, {provider}"
        layers = [", ".join(b for b in core if b), img_layer]
        if microfilm:
            m_str = f"citing NARA microfilm publication {microfilm}"
            if roll:
                m_str += f", roll {roll}"
            layers.append(m_str)
        return _clean_sentence("; ".join(layers))

    if style == "ngsq":
        core = [f"{year} U.S. census", county_state]
        if town:
            core.append(f"town of {town}")
        if ed:
            core.append(f"enumeration district (ED) {ed}")
        if page:
            core.append(f"p. {page}")
        if dwelling:
            core.append(f"dwelling {dwelling}")
        if family:
            core.append(f"family {family}")
        if hh_label:
            core.append(hh_label)
        src_parts = []
        if microfilm:
            na = f"National Archives (NA) microfilm {microfilm}" + (f", roll {roll}" if roll else "")
            src_parts.append(f"imaged from {na}")
        prov_l = provider.lower()
        if "ancestry" in prov_l:
            # NGSQ omits Ancestry collection titles in positive citations
            web = format_url(url, "ngsq", provider, access_date, "first", ign, rules)
            src_parts.append(f"Ancestry ({web})" if web else "Ancestry")
        elif "familysearch" in prov_l and ign:
            fs_ref = format_url(url, "ngsq", provider, access_date, "first", ign, rules)
            src_parts.append(f'in "{collection}," {fs_ref}')
        else:
            web = format_url(url, "ngsq", provider, access_date, "first", ign, rules)
            src_parts.append(f'in "{collection}," {provider}' + (f", {web}" if web else ""))
        note = ", ".join(b for b in core if b)
        if src_parts:
            note += "; " + ", ".join(src_parts)
        return _clean_sentence(note)

    if style == "nehgr":
        core = [f"{year} U.S. Census", full_place]
        if roll:
            core.append(f"roll {roll}")
        if page:
            core.append(f"p. {page}")
        if hh_label:
            core.append(hh_label)
        web = format_url(url, "nehgr", provider, access_date, "first", ign, rules)
        if provider:
            core.append(f"{provider} {web}".strip() if web else provider)
        if microfilm:
            core.append(f"citing NARA microfilm {microfilm}")
        return _clean_sentence(", ".join(b for b in core if b) + f" [hereafter {short_key}]")

    if style == "tag":
        core = [f"{year} U.S. census", full_place]
        if ed:
            core.append(f"ED {ed}")
        if page:
            core.append(f"p. {page}")
        if dwelling:
            core.append(f"dwelling {dwelling}")
        if family:
            core.append(f"family {family}")
        if hh_label:
            core.append(hh_label)
        domain = format_url(url, "tag", provider, access_date, "first", ign, rules) or f"{provider.lower()}.org"
        digital = f"digital image in {collection}, at {domain}"
        if microfilm:
            digital += f", from NARA microfilm {microfilm}" + (f", roll {roll}" if roll else "")
        return _clean_sentence(", ".join(b for b in core if b) + "; " + digital)

    # cmos
    core = [f"{year} U.S. Census", county_state, "population schedule"]
    if town:
        core.append(f"town of {town}")
    if ed:
        core.append(f"ED {ed}")
    if page:
        core.append(f"p. {page}")
    if dwelling:
        core.append(f"dwelling {dwelling}")
    if family:
        core.append(f"family {family}")
    if hh_label:
        core.append(hh_label)
    if provider:
        core.append(provider)
    if url:
        core.append(format_url(url, "cmos", provider, access_date, "first", ign, rules))
    if microfilm:
        core.append(f"NARA microfilm {microfilm}" + (f", roll {roll}" if roll else ""))
    return _clean_sentence(", ".join(b for b in core if b))


def _format_negative(meta: dict[str, Any], style: str, form: str, rules: dict[str, Any]) -> str:
    collection = str(meta.get("collection_title") or meta.get("record_title") or "Source Database").strip()
    provider = str(meta.get("provider") or "Ancestry").strip()
    url = str(meta.get("url") or "").strip()
    access_date = str(meta.get("access_date") or "").strip()
    subject = str(meta.get("subject") or "subject").strip()
    place = format_place(meta, style, form=form, rules=rules)
    short_key = _short_key_from_meta(meta, style)
    acc = format_date(access_date, style, context="access" if style == "nehgr" else "note", rules=rules)

    if form != "first":
        if style == "nehgr":
            return _clean_sentence(short_key)
        if style == "tag":
            domain = format_url(url, "tag", provider, access_date, form, "", rules) or f"{provider.lower()}.com"
            return _clean_sentence(f"Negative search, {collection} at {domain}")
        if style == "ngsq":
            u_str = format_url(url, "ngsq", provider, access_date, "subsequent", "", rules)
            return _clean_sentence(f'Negative search, "{collection}",' + (f" {u_str}" if u_str else ""))
        return _clean_sentence(f'Negative search, "{collection}", {provider}')

    if style == "ngsq":
        u_str = format_url(url, "ngsq", provider, access_date, "first", "", rules)
        loc = f" in {place}" if place else ""
        return _clean_sentence(f'A search of "{collection}",' + (f" {u_str}," if u_str else "") + f" for {subject}{loc} yielded no record")
    if style == "nehgr":
        u_str = format_url(url, "nehgr", provider, access_date, "first", "", rules)
        return _clean_sentence(f'Search of "{collection}", {provider} {u_str}, for {subject} yielded no entries [hereafter {short_key}]')
    if style == "tag":
        domain = format_url(url, "tag", provider, access_date, "first", "", rules) or f"{provider.lower()}.com"
        acc_note = f" (searched {acc})" if acc else ""
        return _clean_sentence(f"A search of {collection} at {domain}{acc_note} for {subject} yielded no record")
    if style == "cmos":
        if form == "bibliography":
            return _clean_sentence(f'{provider}. "{collection}." Database. {url}')
        return _clean_sentence(f'No entry for {subject} appears in "{collection}", {provider}, {format_url(url, "cmos", provider, access_date, "first", "", rules)}')
    # ee
    u_str = format_url(url, "ee", provider, access_date, "first", "", rules)
    loc = f" ({place})" if place else ""
    return _clean_sentence(f'No record for {subject}{loc} was found in "{collection}"; database with images, {provider} {u_str}'.strip())


def _format_general(meta: dict[str, Any], style: str, form: str, rules: dict[str, Any]) -> str:
    record_class = str(meta.get("record_class") or "").lower()
    title = str(meta.get("record_title") or meta.get("article_title") or meta.get("citation") or "").strip()
    author = str(meta.get("author") or "").strip()
    journal = str(meta.get("journal") or "").strip()
    vol = str(meta.get("volume") or "").strip()
    page = str(meta.get("page") or "").strip()
    year = str(meta.get("record_year") or (str(meta.get("event_date", ""))[:4])).strip()
    event_date = str(meta.get("event_date") or "").strip()
    subject = str(meta.get("subject") or "").strip()
    provider = str(meta.get("provider") or "").strip()
    collection = str(meta.get("collection_title") or "").strip()
    repository = str(meta.get("repository") or "").strip()
    microfilm = str(meta.get("microfilm") or "").strip()
    record_group = str(meta.get("record_group") or "").strip()
    ign = str(meta.get("ign") or "").strip()
    url = str(meta.get("url") or "").strip()
    access_date = str(meta.get("access_date") or "").strip()

    short_key = _short_key_from_meta(meta, style)
    place_str = format_place(meta, style, form=form, rules=rules)
    date_fmt = format_date(event_date, style, context="note", rules=rules) if event_date else ""

    if record_class == "article" and author and journal:
        if style == "cmos" and form == "bibliography":
            parts = author.split()
            inv = f"{parts[-1]}, {' '.join(parts[:-1])}" if len(parts) > 1 else author
            vol_part = f"{vol} ({year})" if year else vol
            pg_part = f": {page}" if page else ""
            return _clean_sentence(f'{inv}. "{title}." {journal} {vol_part}{pg_part}')
        if form != "first":
            return _clean_sentence(f"{short_key}" + (f", {page}" if page and page not in short_key else ""))
        vol_part = f"{vol} ({year})" if year else vol
        pg_part = f": {page}" if page else ""
        base = f'{author}, "{title}," {journal} {vol_part}{pg_part}'
        if style == "nehgr":
            base += f" [hereafter {short_key}]"
        return _clean_sentence(base)

    if form != "first":
        if style == "nehgr":
            loc = f", {vol}:{page}" if (vol and page) else (f", p. {page}" if page else "")
            return _clean_sentence(f"{short_key}{loc}")
        bits = [b for b in (place_str, title, subject) if b]
        if style == "ngsq" and vol and page:
            bits.append(f"{vol}:{page}")
        elif page:
            bits.append(f"p. {page}")
        if style == "ngsq" and ign and "familysearch" in provider.lower():
            bits.append(f"IGN {ign}")
        return _clean_sentence(", ".join(bits))

    if style == "cmos" and form == "bibliography":
        bits = [b for b in (place_str, title, repository, provider, url) if b]
        return ". ".join(b.rstrip(".") for b in bits) + "."

    bits: list[str] = []
    if author:
        bits.append(author)
    if place_str:
        bits.append(place_str)
    if title:
        if date_fmt and date_fmt not in title:
            bits.append(f"{title} ({date_fmt})")
        else:
            bits.append(title)
    elif date_fmt:
        bits.append(date_fmt)

    if style == "ngsq":
        if vol and page:
            bits.append(f"{vol}:{page}")
        elif page:
            bits.append(f"p. {page}")
        if record_group:
            bits.append(f"Record Group (RG) {record_group}")
        if subject:
            bits.append(subject)
        if repository:
            bits.append(repository.replace("National Archives", "National Archives (NA)"))
    else:
        if vol:
            bits.append(f"vol. {vol}")
        if page:
            bits.append(f"p. {page}")
        if record_group:
            bits.append(f"RG {record_group}")
        if subject:
            bits.append(subject)
        if repository:
            bits.append(repository)

    main = ", ".join(b for b in bits if b)

    if style == "tag":
        domain = format_url(url, "tag", provider, access_date, "first", ign, rules)
        if provider and domain:
            col = collection or "Online Records"
            main += f"; digital image in {col}, at {domain}"
        return _clean_sentence(main)

    if style == "ngsq":
        prov_l = provider.lower()
        if "familysearch" in prov_l and ign:
            fs_ref = format_url(url, "ngsq", provider, access_date, "first", ign, rules)
            col_part = f'in "{collection}", ' if collection else ""
            main += f"; imaged {col_part}{fs_ref}"
        elif "ancestry" in prov_l:
            web = format_url(url, "ngsq", provider, access_date, "first", ign, rules)
            main += f"; imaged at {web}" if web else "; Ancestry"
        elif url:
            web = format_url(url, "ngsq", provider, access_date, "first", ign, rules)
            main += f"; {web}"
        return _clean_sentence(main)

    if style == "nehgr":
        web = format_url(url, "nehgr", provider, access_date, "first", ign, rules)
        if microfilm:
            main += f", {microfilm}"
        if provider:
            main += f"; {provider} {web}".strip()
        elif web:
            main += f"; {web}"
        return _clean_sentence(f"{main} [hereafter {short_key}]")

    if style == "ee":
        layers = [main]
        if provider or url:
            web = format_url(url, "ee", provider, access_date, "first", ign, rules)
            col_part = f'"{collection}", ' if collection else ""
            layers.append(f"{col_part}digital image, {provider} {web}".strip())
        if repository or microfilm:
            cite_bits = [b for b in (repository, microfilm) if b]
            layers.append("citing " + ", ".join(cite_bits))
        return _clean_sentence("; ".join(layers))

    # cmos first
    if collection:
        main += f', "{collection}"'
    if provider:
        main += f", {provider}"
    if url:
        main += f", {format_url(url, 'cmos', provider, access_date, 'first', ign, rules)}"
    return _clean_sentence(main)


def format_citation(
    meta: dict[str, Any],
    style: str,
    form: str = "first",
    rules: dict[str, Any] | None = None,
) -> str:
    """Format metadata dict into a scholarly citation in the requested style and form."""
    rules = rules or load_rules()
    style = style.lower()
    if style not in STYLES:
        raise ValueError(f"Unsupported citation style '{style}'. Expected one of {', '.join(STYLES)}.")
    form = "subsequent" if form.lower() == "short" else form.lower()

    if style == "nehgr" and form == "key":
        return format_nehgr_key(meta, rules=rules)

    record_class = str(meta.get("record_class") or "").strip().lower()
    is_neg = bool(meta.get("citation_negative")) or record_class == "negative_search"
    if is_neg:
        return _format_negative(meta, style, form, rules)
    if record_class == "census":
        return _format_census(meta, style, form, rules)
    return _format_general(meta, style, form, rules)


def audit_citation(
    text_or_meta: str | dict[str, Any],
    target_style: str = "all",
    rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Audit a citation string or frontmatter dict against scholarly journal rules."""
    rules = rules or load_rules()
    target = target_style.lower()
    errors: list[str] = []
    warnings: list[str] = []

    if isinstance(text_or_meta, dict):
        meta = text_or_meta
        text = str(meta.get("citation") or "").strip()
        if not text and meta:
            text = format_citation(meta, "ee" if target == "all" else target, form="first", rules=rules)
    else:
        meta = {}
        text = str(text_or_meta or "").strip()

    if not text:
        errors.append("Citation text is empty.")
        return {"passed": False, "style": target, "errors": errors, "warnings": warnings}

    # Universal rule: no ibid.
    if re.search(r"\bibid\.?\b", text, re.IGNORECASE):
        errors.append("Forbidden 'ibid.' detected; use an unambiguous short title instead.")

    # Universal rule: no 2-letter USPS postal ZIP state abbreviations after comma/location
    for m in re.finditer(r",\s+([A-Z]{2})(?=[\s,;.\)]|$)", text):
        code = m.group(1)
        if code in USPS_CODES:
            errors.append(f"USPS postal abbreviation '{code}' detected; use traditional non-ZIP state abbreviation or full name.")

    # Unsourced online pedigree database warning / TAG error
    if re.search(r"(Ancestry Public Member Trees?|FamilySearch Family Tree|WikiTree|Geni)\b", text, re.IGNORECASE):
        msg = "Cited an online authored/unsourced pedigree database instead of an original source or analytical study."
        if target == "tag":
            errors.append(f"TAG rejects pedigree databases: {msg}")
        else:
            warnings.append(msg)

    if target in {"ee", "all"}:
        if re.search(r"https?://", text) and "accessed" not in text.lower():
            warnings.append("EE 4th requires an 'accessed DD Month YYYY' date for online sources.")

    if target == "nehgr":
        if "hereafter" not in text.lower() and meta.get("citation_key") is None:
            warnings.append("First full NEHGR note should include '[hereafter Short Title]'.")
        for bad_month in ("Mar.", "Apr.", "Jun.", "Jul."):
            if bad_month in text:
                errors.append(f"NEHGR spells out months with 5 or fewer letters (remove abbreviation '{bad_month}').")
        if re.search(r"\bSept\b(?!\.)", text):
            errors.append("NEHGR requires a period on 'Sept.'.")

    if target == "ngsq":
        if re.search(r"population\s+schedule|pop\.\s*sch\.", text, re.IGNORECASE):
            errors.append("NGSQ (Rev. Dec 2025) omits 'population schedule' / 'pop. sch.' in U.S. census citations.")
        if re.search(r"\b(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.", text):
            errors.append("NGSQ notes use 3-letter month abbreviations without periods (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec).")
        if re.search(r"https?://www\.", text):
            errors.append("NGSQ drops 'http://' / 'https://' when a URL begins with 'www.'.")
        if "IGN" in text and "familysearch.org" in text.lower():
            errors.append("NGSQ omits the FamilySearch URL when citing an Image Group Number (IGN).")

    if target == "tag":
        if re.search(r"https?://|\bwww\.|\.(?:org|com)/\S+", text, re.IGNORECASE):
            errors.append("TAG online citations must use root domain only in Roman type (e.g., familysearch.org, ancestry.com) without scheme or deep link path.")

    return {
        "passed": len(errors) == 0,
        "style": target,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Format and audit scholarly genealogical citations across EE, CMOS, NEHGR, NGSQ, and TAG.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", type=Path, help="Path to Markdown source note with YAML frontmatter or JSON file.")
    src.add_argument("--stdin", action="store_true", help="Read frontmatter/JSON or raw citation line from stdin.")
    parser.add_argument("--style", default="all", choices=[*STYLES, "all"], help="Target style (default: all).")
    parser.add_argument("--form", default="first", choices=["first", "subsequent", "short", "bibliography", "key"], help="Citation form (default: first).")
    parser.add_argument("--audit", action="store_true", help="Audit the input citation for rule violations.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON output.")
    args = parser.parse_args(argv)

    raw_text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
    meta = parse_frontmatter(raw_text)
    if not meta and raw_text.strip():
        meta = {"citation": raw_text.strip()}

    rules = load_rules()
    target_styles = list(STYLES) if args.style == "all" else [args.style]

    if args.audit:
        audit_input: str | dict[str, Any] = meta if len(meta) > 1 or "citation" not in meta else meta["citation"]
        results = {s: audit_citation(audit_input, target_style=s, rules=rules) for s in target_styles}
        if args.as_json:
            print(json.dumps(results, indent=2, ensure_ascii=False))
        else:
            for s, res in results.items():
                status = "PASS" if res["passed"] else "FAIL"
                print(f"[{s.upper()}] {status}")
                for err in res["errors"]:
                    print(f"  ERROR: {err}")
                for warn in res["warnings"]:
                    print(f"  WARN:  {warn}")
        return 0 if all(r["passed"] for r in results.values()) else 1

    rendered: dict[str, Any] = {}
    for s in target_styles:
        entry: dict[str, str] = {"first": format_citation(meta, s, "first", rules)}
        if args.form == "first":
            entry["subsequent"] = format_citation(meta, s, "subsequent", rules)
            if s == "nehgr":
                entry["key"] = format_nehgr_key(meta, rules)
            elif s == "cmos":
                entry["bibliography"] = format_citation(meta, s, "bibliography", rules)
        else:
            entry[args.form] = format_citation(meta, s, args.form, rules)
        rendered[s] = entry

    if args.as_json:
        print(json.dumps(rendered, indent=2, ensure_ascii=False))
    else:
        for s, forms in rendered.items():
            print(f"=== {s.upper()} ===")
            for fname, val in forms.items():
                print(f"  {fname}: {val}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
