#!/usr/bin/env python3
"""Offline unit tests for scripts/chronam-search.py using synthetic LOC JSON fixtures."""

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT_PATH = Path(__file__).resolve().parent / "chronam-search.py"
SPEC = importlib.util.spec_from_file_location("chronam_search", SCRIPT_PATH)
assert SPEC and SPEC.loader
cs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cs)


SYNTHETIC_LOC_PAYLOAD = {
    "results": [
        {
            "id": "https://www.loc.gov/resource/sn83045462/1887-09-14/ed-1/?sp=3",
            "title": "Paxton Gazette, September 14, 1887",
            "partof_title": ["Paxton Gazette"],
            "date": "1887-09-14",
            "location_city": ["paxton"],
            "location_state": ["massachusetts"],
            "page": "3",
            "subject_person": "Thomas Aldridge obituary notice",
        }
    ]
}


class ChronAmSearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = cs.load_rules()

    def test_build_query_url(self) -> None:
        url = cs.build_query_url("Thomas Aldridge", state="Massachusetts", date_start=1880, date_end=1895, per_page=10)
        self.assertTrue(url.startswith("https://www.loc.gov/collections/chronicling-america/?"))
        self.assertIn("fo=json", url)
        self.assertIn("location_state%3Amassachusetts", url)
        self.assertIn("dates=1880%2F1895", url)

    def test_parse_and_format_all_five_styles(self) -> None:
        hits = cs.parse_loc_response(SYNTHETIC_LOC_PAYLOAD)
        self.assertEqual(len(hits), 1)
        hit = hits[0]

        ee = cs.format_newspaper_citation(hit, "ee", "2026-04-12", "first", self.rules)
        self.assertIn("Massachusetts", ee)
        self.assertIn("https://www.loc.gov/", ee)
        self.assertIn("accessed 12 April 2026", ee)

        nehgr = cs.format_newspaper_citation(hit, "nehgr", "2026-04-12", "first", self.rules)
        self.assertIn("Mass.", nehgr)
        self.assertIn("14 Sept. 1887", nehgr)
        self.assertIn("[hereafter", nehgr)

        ngsq = cs.format_newspaper_citation(hit, "ngsq", "2026-04-12", "first", self.rules)
        self.assertIn("14 Sep 1887", ngsq)
        self.assertIn("accessed 12 Apr 2026", ngsq)
        self.assertIn("www.loc.gov/", ngsq)
        self.assertNotIn("https://www.", ngsq)
        self.assertNotIn(" MA", ngsq)

        tag = cs.format_newspaper_citation(hit, "tag", "2026-04-12", "first", self.rules)
        self.assertTrue(tag.endswith("at loc.gov."))
        self.assertNotIn("ibid", tag.lower())

        cmos_bib = cs.format_newspaper_citation(hit, "cmos", "2026-04-12", "bibliography", self.rules)
        self.assertIn("Library of Congress", cmos_bib)

    def test_cli_dry_run_and_from_json(self) -> None:
        dry = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--query", "Aldridge", "--state", "Massachusetts", "--dry-run", "--json"],
            text=True,
            capture_output=True,
            check=True,
        )
        dry_json = json.loads(dry.stdout)
        self.assertTrue(dry_json["dry_run"])
        self.assertIn("fo=json", dry_json["query_url"])

        with TemporaryDirectory() as tmp:
            fp = Path(tmp) / "loc.json"
            fp.write_text(json.dumps(SYNTHETIC_LOC_PAYLOAD), encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--from-json", str(fp), "--style", "ngsq", "--access-date", "2026-12-14", "--json"],
                text=True,
                capture_output=True,
                check=True,
            )
            res = json.loads(run.stdout)
            self.assertEqual(res["count"], 1)
            self.assertIn("14 Sep 1887", res["results"][0]["citations"]["ngsq"])


if __name__ == "__main__":
    unittest.main()
