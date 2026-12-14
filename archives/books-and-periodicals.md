---
type: archive-guide
title: "Free Books, Periodicals, and Published Compilations"
last_verified: 2026-12-14
access_checked: manual
tags: [genealogy, archives, books, periodicals]
---

# Free Books, Periodicals, and Published Compilations

Digitized local histories, genealogical society journals, city directories, and archival reports provide essential clues and citations. Treat compiled books and journals as `authored` or `derivative` works, and trace cited facts back to the underlying `original` records whenever possible.

## Book Repositories

- **FamilySearch Digital Library** (https://www.familysearch.org/en/library/books/): Over 500,000 digitized family histories, local histories, and compiled genealogies (`free_account` or `open` depending on rights).
- **Internet Archive** (https://archive.org): Millions of scanned books, city directories, regimental histories, and local publications (`open`). Use "Search text contents" inside a volume to locate surname mentions.
- **HathiTrust** (https://www.hathitrust.org): University-digitized historical volumes, state Adjutant General reports, and gazetteers (`open` for public domain works).
- **Google Books** (https://books.google.com): Full-text search across 19th-century and early 20th-century biographies, county histories, and statutory compilations (`open`).
- **Open Library** (https://openlibrary.org) and **Project Gutenberg** (https://www.gutenberg.org): Borrowable and plain-text public-domain works (`open`).

## Periodical Index & Open-Access Journals

- **PERSI (Periodical Source Index)** (https://www.genealogycenter.info/persi/): Allen County Public Library index covering more than 3.2 million genealogy and local history journal citations (`open`).
- **NGS Free Resources** (https://www.ngsgenealogy.org/free-resources/): Free guides, charts, and research templates from the National Genealogical Society (`open`).
- **Pre-1929 *NEHGR* and *NYG&B Record***: Early volumes of the *New England Historical and Genealogical Register* and *New York Genealogical and Biographical Record* on Internet Archive and HathiTrust (`open`).
- **JSTOR Free Tier**: Up to 100 free read-online articles per month, valuable for Irish county historical journals (`freemium_index`).
- **FIBIS Back Issues**: Free back issues of the Families in British India Society journal (`open`).
- **Smithsonian Bureau of American Ethnology (BAE)**: Annual Reports and Bulletins digitized online (`open`).

## Historic Newspapers & Chronicling America (`loc.gov` JSON API)

- **URL**: `https://www.loc.gov/collections/chronicling-america/?fo=json` (`open`)
- **Replacement for legacy HTML scrapers**: Use the official Library of Congress JSON endpoint (`?fo=json`) instead of brittle HTML BeautifulSoup scrapers when automating historic U.S. newspaper searches (1756–1963).
- **Helper CLI**: [`scripts/chronam-search.py`](../scripts/chronam-search.py) builds filtered `loc.gov` API queries (`--dry-run` builds the offline URL; `--from-json` parses saved responses) and renders hits across EE 4th, CMOS 18th, NEHGR, NGSQ (Dec 2025), and TAG (`loc.gov` root domain).
- **GPS rule for newspaper OCR**: Automated OCR transcripts are noisy and `derivative` (`is_ai_draft: true`). Always open and read the scanned page image (`url` / PDF / JP2) before citing an obituary, marriage notice, or legal advertisement as evidence.
