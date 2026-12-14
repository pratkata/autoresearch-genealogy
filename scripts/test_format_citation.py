#!/usr/bin/env python3
"""Unit tests for scripts/format-citation.py."""

import importlib.util
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "format-citation.py"
SPEC = importlib.util.spec_from_file_location("format_citation", SCRIPT_PATH)
assert SPEC and SPEC.loader
fc = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fc)


SAMPLE_CENSUS_MD = """---
type: source-citation
record_class: census
record_year: "1880"
town: Paxton
county: Worcester County
state: Massachusetts
record_title: U.S. Census
collection_title: United States Census, 1880
provider: FamilySearch
url: https://www.familysearch.org/ark:/61903/1:1:example
access_date: 2026-04-12
page: 14B
ed: "812"
dwelling: "132"
family: "141"
ign: "5160809"
microfilm: T9
roll: "564"
subject: Thomas Aldridge
citation_key: 1880 U.S. Census, Paxton, Mass.
---
Body text.
"""


class FormatCitationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = fc.load_rules()

    def test_format_date_styles(self) -> None:
        # NEHGR 5-letter rule: Sept. abbreviated, March & April spelled out
        self.assertEqual(fc.format_date("2026-09-28", "nehgr", "note", self.rules), "28 Sept. 2026")
        self.assertEqual(fc.format_date("2026-04-12", "nehgr", "note", self.rules), "12 April 2026")
        self.assertEqual(fc.format_date("1837-11-01", "nehgr", "prose", self.rules), "1 November 1837")
        # NGSQ 3-letter no-period in notes, full in prose/court_term
        self.assertEqual(fc.format_date("2026-09-28", "ngsq", "note", self.rules), "28 Sep 2026")
        self.assertEqual(fc.format_date("2026-04-12", "ngsq", "note", self.rules), "12 Apr 2026")
        self.assertEqual(fc.format_date("1840-10-05", "ngsq", "court_term", self.rules), "5 October 1840")
        # Double dates preserved
        self.assertEqual(fc.format_date("1714/5", "nehgr", "prose", self.rules), "1714/5")

    def test_format_place_rules(self) -> None:
        # Ohio, Idaho, Iowa, Maine, Texas, Utah, Alaska, Hawaii spelled out in NEHGR; Mass., Conn., N.C. abbreviated
        self.assertEqual(
            fc.format_place({"town": "Coshocton", "county": "Coshocton County", "state": "OH"}, "nehgr", "first", self.rules),
            "Coshocton, Coshocton Co., Ohio",
        )
        self.assertEqual(
            fc.format_place({"town": "Paxton", "county": "Worcester County", "state": "MA"}, "nehgr", "first", self.rules),
            "Paxton, Worcester Co., Mass.",
        )
        # Non-U.S. places spelled out in NGSQ in both first and subsequent notes
        non_us = {"town": "Bury St Edmunds", "county": "Suffolk", "country": "England"}
        self.assertEqual(fc.format_place(non_us, "ngsq", "first", self.rules), "Bury St Edmunds, Suffolk, England")
        self.assertEqual(fc.format_place(non_us, "ngsq", "subsequent", self.rules), "Bury St Edmunds, Suffolk, England")

    def test_format_url_rules(self) -> None:
        # TAG uses root domain only
        self.assertEqual(fc.format_url("https://www.familysearch.org/ark:/61903/1:1:example", "tag"), "familysearch.org")
        # NGSQ drops https:// when www. present; preserves https:// if no www.
        self.assertEqual(
            fc.format_url("https://www.ancestry.com/search/collections/9049", "ngsq", "Ancestry", "2026-04-16", "first", "", self.rules),
            "www.ancestry.com/search/collections/9049, accessed 16 Apr 2026",
        )
        self.assertEqual(
            fc.format_url("https://archive.example.org/item/1", "ngsq", "Other", "2026-04-16", "first", "", self.rules),
            "https://archive.example.org/item/1, accessed 16 Apr 2026",
        )
        # NGSQ FamilySearch IGN omits URL and abbreviates after first use
        self.assertEqual(
            fc.format_url("https://www.familysearch.org/ark:/61903/1:1:example", "ngsq", "FamilySearch", "2026-04-12", "first", "5160809", self.rules),
            "FamilySearch, Image Group Number (IGN) 5160809, accessed 12 Apr 2026",
        )
        self.assertEqual(
            fc.format_url("https://www.familysearch.org/ark:/61903/1:1:example", "ngsq", "FamilySearch", "2026-04-12", "subsequent", "5160809", self.rules),
            "IGN 5160809",
        )

    def test_format_citation_all_styles_and_forms(self) -> None:
        meta = fc.parse_frontmatter(SAMPLE_CENSUS_MD)

        ee_first = fc.format_citation(meta, "ee", "first", self.rules)
        self.assertIn("population schedule", ee_first)
        self.assertIn("https://www.familysearch.org", ee_first)
        self.assertNotIn("ibid", ee_first.lower())

        ngsq_first = fc.format_citation(meta, "ngsq", "first", self.rules)
        self.assertNotIn("population schedule", ngsq_first.lower())
        self.assertIn("enumeration district (ED) 812", ngsq_first)
        self.assertIn("Image Group Number (IGN) 5160809", ngsq_first)
        self.assertNotIn("familysearch.org", ngsq_first.lower())

        ngsq_sub = fc.format_citation(meta, "ngsq", "subsequent", self.rules)
        self.assertIn("dwell. 132", ngsq_sub)
        self.assertIn("fam. 141", ngsq_sub)
        self.assertIn("IGN 5160809", ngsq_sub)

        nehgr_first = fc.format_citation(meta, "nehgr", "first", self.rules)
        self.assertIn("[hereafter 1880 U.S. Census, Paxton, Mass.]", nehgr_first)
        self.assertEqual(fc.format_citation(meta, "nehgr", "subsequent", self.rules), "1880 U.S. Census, Paxton, Mass., p. 14B.")
        key_entry = fc.format_nehgr_key(meta, self.rules)
        self.assertTrue(key_entry.startswith("1880 U.S. Census, Paxton, Mass. — "))
        self.assertNotIn("[hereafter", key_entry)

        tag_first = fc.format_citation(meta, "tag", "first", self.rules)
        self.assertIn("at familysearch.org", tag_first)
        self.assertNotIn("https://", tag_first)

        cmos_bib = fc.format_citation(meta, "cmos", "bibliography", self.rules)
        self.assertIn("U.S. Bureau of the Census", cmos_bib)

    def test_negative_search_keeps_ancestry_title_in_ngsq(self) -> None:
        meta = {
            "record_class": "negative_search",
            "citation_negative": True,
            "collection_title": "Massachusetts, U.S., Town and Vital Records, 1620-1988",
            "provider": "Ancestry",
            "url": "https://www.ancestry.com/search/collections/2495",
            "access_date": "2026-04-20",
            "subject": "Samuel Whitmore and Mercy Fowler",
            "county": "Worcester County",
            "state": "MA",
        }
        ngsq = fc.format_citation(meta, "ngsq", "first", self.rules)
        self.assertIn("Massachusetts, U.S., Town and Vital Records", ngsq)
        self.assertIn("www.ancestry.com/search/collections/2495", ngsq)
        self.assertNotIn("https://", ngsq)

    def test_audit_citation_flags_violations(self) -> None:
        # Reject ibid and USPS 2-letter code
        bad_universal = fc.audit_citation("Ibid., Worcester Co., MA, p. 12.", "all", self.rules)
        self.assertFalse(bad_universal["passed"])
        self.assertEqual(len(bad_universal["errors"]), 2)

        # Reject NGSQ population schedule + period on Sep.
        bad_ngsq = fc.audit_citation("1880 U.S. census, Worcester Co., Mass., population schedule, accessed 12 Sep. 2026.", "ngsq", self.rules)
        self.assertFalse(bad_ngsq["passed"])
        self.assertGreaterEqual(len(bad_ngsq["errors"]), 2)

        # Reject TAG deep link and pedigree tree
        bad_tag = fc.audit_citation("Ancestry Public Member Trees, https://www.ancestry.com/family-tree/person/1.", "tag", self.rules)
        self.assertFalse(bad_tag["passed"])

    def test_cli_stdin_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--stdin", "--style", "ngsq", "--json"],
            input=SAMPLE_CENSUS_MD,
            text=True,
            capture_output=True,
            check=True,
        )
        parsed = json.loads(proc.stdout)
        self.assertIn("ngsq", parsed)
        self.assertIn("first", parsed["ngsq"])
        self.assertIn("subsequent", parsed["ngsq"])


if __name__ == "__main__":
    unittest.main()
