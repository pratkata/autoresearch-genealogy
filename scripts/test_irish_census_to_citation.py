#!/usr/bin/env python3
"""Offline unit tests for scripts/irish-census-to-citation.py (synthetic data only)."""

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "irish-census-to-citation.py"
SPEC = importlib.util.spec_from_file_location("irish_census_to_citation", SCRIPT_PATH)
assert SPEC and SPEC.loader
icc = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(icc)


SYNTHETIC_1926 = {
    "ref": "1926:991234",
    "name": "Patrick Brennan",
    "age": 54,
    "place": "Knockaunbrandaun, Kilronan, Waterford",
    "household_key": "1926:IG-77",
    "year": 1926,
    "scan_url": "https://c26-api.nationalarchives.ie/api/census/scan/991234?form=A",
}

SYNTHETIC_1911 = {
    "ref": "1911:3666567",
    "name": "Mary Brennan",
    "age": 38,
    "place": "Knockaunbrandaun, Ballymacarbry, Waterford",
    "household_key": "1911:IG-44",
    "year": 1911,
}

SYNTHETIC_C19 = {
    "ref": "1851:c19-4201",
    "name": "Thomas Connolly",
    "age": 60,
    "place": "Moygarriff, Ballinderry, Upper Massereene, Antrim",
    "year": 1851,
}

SYNTHETIC_CIVIL_MARRIAGE = {
    "ref": "bmd:cima-1689162",
    "record_id": "cima-1689162",
    "event": "marriage",
    "source": "civil",
    "date": "1882-09-07",
    "date_raw": "07 September 1882",
    "parties": ["Patrick Brennan", "Mary Connolly"],
    "meta": {
        "SR District/Reg Area": "Clonmel",
        "Group Registration ID": "2489112",
    },
}

SYNTHETIC_CHURCH_BAPTISM = {
    "ref": "bmd:e768beed6b-242319",
    "record_id": "e768beed6b-242319",
    "event": "baptism",
    "source": "church",
    "date": "1864-04-19",
    "date_raw": "19 April 1864",
    "parties": ["Johanna Connolly"],
    "meta": {"Area": "Clogheen, Tipperary"},
}


class IrishCensusToCitationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = icc.load_rules()

    def test_1926_and_1911_and_c19_census_styles(self) -> None:
        ngsq = icc.format_record(SYNTHETIC_1926, "ngsq", "2026-09-14", "first", self.rules)
        self.assertIn("1926 Census of Ireland", ngsq)
        self.assertIn("Knockaunbrandaun, Kilronan, Waterford, Ireland", ngsq)
        self.assertIn("14 Sep 2026", ngsq)
        # nationalarchives endpoint has no www., so https:// stays in NGSQ
        self.assertIn("https://c26-api.nationalarchives.ie", ngsq)
        self.assertNotIn("ibid", ngsq.lower())

        tag = icc.format_record(SYNTHETIC_1911, "tag", "2026-09-14", "first", self.rules)
        self.assertTrue(tag.endswith("at nationalarchives.ie."))

        ee_c19 = icc.format_record(SYNTHETIC_C19, "ee", "2026-09-14", "first", self.rules)
        self.assertIn("Pre-Famine Fragment", ee_c19)
        self.assertIn("14 September 2026", ee_c19)

    def test_civil_marriage_and_church_baptism_rules(self) -> None:
        # NGSQ uses en dash between marriage names, 3-letter periodless month, www. without https://
        ngsq_mar = icc.format_record(SYNTHETIC_CIVIL_MARRIAGE, "ngsq", "2026-09-14", "first", self.rules)
        self.assertIn("Patrick Brennan–Mary Connolly", ngsq_mar)
        self.assertIn("7 Sep 1882", ngsq_mar)
        self.assertIn("Clonmel, Ireland", ngsq_mar)
        self.assertIn("www.irishgenealogy.ie/view/?record_id=cima-1689162", ngsq_mar)
        self.assertNotIn("https://www.", ngsq_mar)

        # NEHGR uses 5-letter month rule in notes (Sept. vs April) and [hereafter ...]
        nehgr_mar = icc.format_record(SYNTHETIC_CIVIL_MARRIAGE, "nehgr", "2026-09-14", "first", self.rules)
        self.assertIn("7 Sept. 1882", nehgr_mar)
        self.assertIn("[hereafter Marriage, Patrick Brennan & Mary Connolly (1882)]", nehgr_mar)

        nehgr_bap = icc.format_record(SYNTHETIC_CHURCH_BAPTISM, "nehgr", "2026-09-14", "first", self.rules)
        self.assertIn("19 April 1864", nehgr_bap)

        tag_bap = icc.format_record(SYNTHETIC_CHURCH_BAPTISM, "tag", "2026-09-14", "first", self.rules)
        self.assertIn("at irishgenealogy.ie.", tag_bap)

    def test_frontmatter_generation(self) -> None:
        fm = icc.render_frontmatter(SYNTHETIC_CIVIL_MARRIAGE, "2026-12-14", self.rules)
        self.assertIn("type: source-citation", fm)
        self.assertIn("country: Ireland", fm)
        self.assertIn("record_class: vital", fm)

    def test_cli_stdin_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--stdin", "--style", "all", "--access-date", "2026-12-14", "--json"],
            input=json.dumps(SYNTHETIC_1926),
            text=True,
            capture_output=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertEqual(set(data.keys()), {"ee", "cmos", "nehgr", "ngsq", "tag"})
        self.assertIn("key", data["nehgr"])
        self.assertIn("bibliography", data["cmos"])


if __name__ == "__main__":
    unittest.main()
