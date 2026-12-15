---
type: archive-guide
title: "Ireland"
last_verified: 2026-12-14
access_checked: manual
tags: [genealogy, archives]
---

# Ireland

Irish genealogical research is uniquely difficult. The 1922 Four Courts fire destroyed centuries of Church of Ireland parish registers and nearly all pre-1901 census returns. The 1821 to 1851 censuses were pulped by government order. This catastrophic loss creates heavy reliance on "census substitutes" and makes every surviving record more valuable.

## Key Databases

### IrishGenealogy.ie
- **URL**: https://www.irishgenealogy.ie
- **Coverage**: Civil registration indexes and images (Births 1864 to 1925, Marriages 1845 to 1950, Deaths 1864 to 1975, rolling privacy windows) plus select church records.
- **Cost**: Free (`open`)
- **Searchable**: Yes (by name, date range, event type, registration district)
- **AI accessibility**: AI-searchable. Results are structured HTML.

### National Archives of Ireland (NAI)
- **URL**: https://www.genealogy.nationalarchives.ie
- **Coverage**: 1901 and 1911 Censuses (plus the 1926 Census rollout starting April 2026), Tithe Applotment Books (1823 to 1837), Soldiers' Wills, Will Calendars (1858 to 1922), and Valuation House/Field Books.
- **Cost**: Free (`open`)
- **Searchable**: Yes (by name, townland, county)
- **AI accessibility**: AI-searchable. Both index and original images available.

### Irish Census & BMD MCP Server (`irish-census-mcp`)
- **URL**: https://github.com/pratkata/irish-census-mcp (secret-free client config template in `data/routing-templates/irish-census-mcp.json`)
- **Coverage**: Unified local FastMCP 2 gateway querying NAI 1821–1851 surviving pre-Famine fragments (~497k rows), NAI 1901 & 1911 whole-island censuses (32 counties), NAI 1926 Free State census (26 counties), and `irishgenealogy.ie` civil & church BMDs.
- **MCP Tools**: `resolve_place`, `search_people`, `get_household`, `get_person`, `find_relatives`, `get_scan_url`, `bmd_search`, `bmd_get_record`, `bmd_get_image_url`, `bmd_search_relatives`.
- **GPS & Privacy Guardrails**:
  - **Deceased ancestors only**: Never run MCP lookups on living or `life_status: unknown` individuals.
  - **Verify original scans**: Treat index rows and `parent_household_candidates` heuristic scores as leads (`derivative`) until visually inspecting the Form A / Form B census scan (`get_scan_url`) or BMD register PDF (`bmd_get_image_url`).
  - **Stable citation URLs & NAI terms**: Cite the permanent API endpoint returned by `get_scan_url` (never the temporary 30-minute redirected storage link). Respect NAI's Site Usage Policy (personal genealogical research only; never redistribute bulk scraped census transcripts in public repositories).
  - **Journal formatting**: Convert MCP JSON records to EE 4th, CMOS 18th, NEHGR, NGSQ (Dec 2025), or TAG citations (keeping Irish placenames spelled out in full) with [`scripts/irish-census-to-citation.py`](../scripts/irish-census-to-citation.py).

### National Library of Ireland Catholic Parish Registers
- **URL**: https://registers.nli.ie
- **Coverage**: Over 1,000 digitized Catholic parish registers, mostly 1740s to 1880s. Baptisms, marriages, and some burials. Cross-reference indexes on FamilySearch.
- **Cost**: Free (`open`)
- **Searchable**: Browse-only (navigate by diocese and parish)
- **AI accessibility**: Browser-only. Records are scanned microfilm images.

### Griffith's Valuation (Ask About Ireland)
- **URL**: https://www.askaboutireland.ie/griffith-valuation
- **Coverage**: 1847 to 1864 property valuation covering all of Ireland plus historic Ordnance Survey maps. Lists every head of household, townland, landlord, and property description.
- **Cost**: Free (`open`)
- **Searchable**: Yes (by surname and county/parish)
- **AI accessibility**: AI-searchable. Results are structured tables.

### Townlands.ie, Logainm.ie, Virtual Record Treasury, and CELT
- **URLs**: https://www.townlands.ie, https://www.logainm.ie, https://virtualtreasury.ie, https://celt.ucc.ie
- **Coverage**: Geographic and townland references, Irish placenames database, reconstructed Four Courts archival surrogates, and historical texts.
- **Cost**: Free (`open`)

### Irish Graveyards and Historic Graves
- **URLs**: https://www.irishgraveyards.ie and https://historicgraves.com
- **Coverage**: Headstone surveys, inscriptions, and GPS-tagged graveyard records across Ireland.
- **Cost**: Free (`open`)

### PRONI (Public Record Office of Northern Ireland)
- **URL**: https://www.nidirect.gov.uk/proni
- **Coverage**: Northern Ireland Will Calendars (1858 to 1965), Ulster Covenant (1912), Valuation Revision Books (1864 to 1933), church records, and estate papers for the six counties.
- **Cost**: Free (`open`)
- **AI accessibility**: Partially AI-readable

### County Libraries and Military Archives of Ireland
- **URLs**: https://www.clarelibrary.ie and https://www.militaryarchives.ie
- **Coverage**: Clare County Library, Cork City and County Archives, Donegal and Mayo County Libraries; Military Archives of Ireland (Bureau of Military History 1913 to 1921, Military Service Pensions, 1922 Army Census).
- **Cost**: Free (`open`)

### RootsIreland
- **URL**: https://www.rootsireland.ie
- **Coverage**: County heritage centre parish and civil transcripts (`freemium_index`: free index search, paid subscription to view full transcripts).

### FindMyPast and Ancestry
- **URLs**: https://www.findmypast.ie/ and https://www.ancestry.com/
- **Coverage**: Irish collections including censuses, parish registers, Landed Estates Court records, and newspapers.
- **Cost**: Subscription
- **AI accessibility**: Browser-only (subscription required)

### FamilySearch (Ireland collections)
- **URL**: https://www.familysearch.org/
- **Coverage**: Indexed civil registration, Catholic parish register indexes, and Tithe Applotment Books.
- **Cost**: Free (`free_account`)
- **AI accessibility**: Browser-only for individual records

## Census Substitutes

Since the pre-1901 censuses are destroyed, Irish researchers must reconstruct family information from alternative sources. These "census substitutes" are the backbone of pre-1901 Irish research:

| Source | Date Range | What It Records |
|---|---|---|
| Griffith's Valuation | 1847 to 1864 | Head of household, townland, landlord, property description |
| Tithe Applotment Books | 1820s to 1830s | Land occupiers liable for church tithes |
| Hearth Money Rolls | 1660s | Households taxed by number of hearths |
| Flax Growers Lists | 1796 | Farmers who received spinning wheel premiums |
| Freeholders Lists | Various (1700s to 1800s) | Men eligible to vote based on property |
| Petty Sessions Court Records | 1850s onward | Local court proceedings (names, addresses, occupations) |
| Landed Estates Court Rentals | 1850s to 1880s | Tenants on bankrupt estates |

## The Townland Problem

Irish records are organized by a geographic hierarchy: **townland, parish, barony, county, province**. The townland is the smallest unit; there are roughly 60,000 townlands in Ireland, many sharing names across different counties.

If you do not know which townland your ancestor lived in, finding records is extremely difficult. The 1901 and 1911 censuses are searchable by name and are the best starting point for identifying the townland. Once you have the townland, you can search Griffith's Valuation for the same location and work backward through earlier records.

The Townlands Index (https://www.townlands.ie/) maps every townland to its parish, barony, county, and poor law union.

## Naming Conventions

### Gaelic Prefixes
- **O'** (Ó): "grandson of" or "descendant of" (Ó Briain = descendant of Brian)
- **Mac/Mc**: "son of" (Mac Carthaigh = son of Carthach)

### Anglicization
Irish names were systematically anglicized over centuries. The same Gaelic name can appear in many English forms:

- Ó Suilleabháin became O'Sullivan, then Sullivan
- Mac Giolla Phádraig became Fitzpatrick or Kilpatrick
- Ó Murchú became Murphy or Morchoe

A single family might appear as O'Sullivan in one record, Sullivan in the next, and even "Silvane" in an English-language document. Always search for multiple spelling variants.

### Townland as Identifier
In rural Ireland, people were often distinguished by their townland rather than by a unique surname. "Patrick Murphy of Ballynahinch" and "Patrick Murphy of Knockanore" were two different people, even in the same parish.

## Search Strategy

1. Start with the 1901, 1911, and 1926 censuses at https://www.genealogy.nationalarchives.ie/ (or locally via `irish-census-mcp` for deceased ancestors) to locate your ancestor's townland and household, then verify the original Form A/B scan
2. Search Griffith's Valuation for the same townland (1847 to 1864) to find the previous generation
3. Identify the Catholic diocese for that townland, then search parish registers at https://registers.nli.ie/
4. Check IrishGenealogy.ie for civil registration records (births, marriages, deaths from 1864+)
5. Search Tithe Applotment Books for the same townland (1820s to 1830s) for an earlier generation
6. For Northern Ireland families, check PRONI collections in parallel

## Common Pitfalls

- **Assuming all Irish records are destroyed.** The Four Courts fire was devastating, but many records survive: Catholic parish registers (most were held locally, not at the Four Courts), civil registration from 1864, Griffith's Valuation, the 1901 and 1911 censuses, and wills proved at district registries.
- **Confusing townlands with the same name.** There are multiple townlands called "Ballymore," "Kilmore," and "Knocknagree" across different counties. Always confirm the county and parish.
- **Not knowing which diocese a parish belongs to.** Catholic diocesan boundaries do not follow county boundaries. A parish in County Cork might belong to the Diocese of Cloyne, Cork and Ross, or Kerry. The NLI register viewer organizes by diocese, not county.
- **Overlooking Northern Ireland records at PRONI.** If your ancestor came from any of the six counties, PRONI holds extensive records that may not appear in Republic of Ireland databases.
- **Ignoring the Famine gap.** The Great Famine (1845 to 1852) caused massive emigration, death, and displacement. Families present in Tithe Applotment Books (1820s to 1830s) may be absent from Griffith's Valuation (1847 to 1864) because they died, emigrated, or moved.
- **Searching by surname alone.** In areas with high surname concentration (Sullivan in Kerry, Murphy in Cork, Kelly in Galway), you must combine surname with townland, parish, or spouse's name to get useful results.
