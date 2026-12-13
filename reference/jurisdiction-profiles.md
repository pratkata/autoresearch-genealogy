# Jurisdiction Profiles

Genealogical records are filed under the administrative boundaries that existed **at the time an event occurred**. Vault location notes should capture both historical (as recorded) and modern jurisdictions while separating civil boundaries from ecclesiastical or tribal boundaries.

## Master Jurisdiction Schema

Use `vault-template/templates/jurisdiction-profile.md` or add these fields to `region.md` frontmatter:

```json
{
  "place_as_recorded": "string (exact text from source)",
  "date_range": "string (e.g., 1845-1880)",
  "country_or_sovereign_nation": "string",
  "top_level_division": "string (State / Province / Presidency / Territory)",
  "intermediate_division": "string (County / District / Registration District / BIA Agency)",
  "local_civil_unit": "string (Township / Civil Parish / Municipality / Tehsil / Taluk)",
  "ecclesiastical_or_community_unit": "string (Church Parish / Congregation / Village / Band / Clan)",
  "micro_land_description": "string (Townland / Lot & Concession / Sec-Twp-Rng / Survey No.)",
  "modern": "string (current modern jurisdiction equivalent)",
  "boundary_changes_noted": "string",
  "primary_repositories": ["string"],
  "source_citation_id": "string"
}
```

## Region Field Mapping

Machine-readable presets live in [regions.json](../data/regions.json).

| Region | Top-Level Division | Intermediate Division | Local Civil & Land Units | Ecclesiastical / Tribal / Community Units |
|---|---|---|---|---|
| United States | State or Territory | County (Parish in LA; Borough or Census Area in AK) | Township, Town, City, Ward; Public Land Survey (`Sec-Twp-Rng`) or Metes and Bounds | Church Parish / Congregation; Cemetery District |
| Canada | Province or Territory | County, District, or Census Division | Township, Parish (NB/QC), Municipality, Lot & Concession (ON), `Sec-Twp-Rng` (West) | Catholic Parish (*Paroisse*), Anglican/Presbyterian Parish, Registration District |
| Ireland | Province (Ulster, Munster, Leinster, Connacht) | County; Poor Law Union (PLU) / Superintendent Registrar's District (SRD) | Civil Parish, Barony, District Electoral Division (DED), **Townland** (smallest official land unit) | Catholic Parish, Church of Ireland Parish, Presbyterian Congregation |
| Scotland | Country / Historic County (Shire) | Registration District (post-1855), Sheriff Court District | Civil Parish, Burgh (Royal or Police), Island / Estate | Church of Scotland (*Quoad Omnia* / *Quoad Sacra*), Free Church, Catholic Parish |
| India | State / Union Territory (modern) or Presidency / Princely State (pre-1947) | District (*Zila*), Collectorate, or Cantonment | Tehsil / Taluk / Mandal, Municipality, Revenue Village (*Mauza*), Survey/Plot No. | Ecclesiastical Diocese/Parish (colonial), Temple/Mosque/Gurdwara, *Gotra* / *Kula* |
| Native American (U.S.) | Sovereign Tribal Nation / Confederacy; U.S. State/Territory | BIA Regional Office & **BIA Agency** | Reservation, Allotment District, Land Cession Area, Indian School / Hospital | Band, Clan, Township/Village, Tribal Enrollment Jurisdiction |

## Key Rules

1. **Record as of the event date**: Log both historical boundaries and modern equivalents when counties, districts, or states split.
2. **Separate civil from religious**: In Ireland, Scotland, and Quebec, civil parishes and church parishes frequently have different names and boundaries.
3. **Prioritize the smallest land unit**: Always capture the **Townland** (Ireland), **Lot and Concession** (Ontario), or **Section-Township-Range** (U.S./Western Canada) to tie vital records to land and valuation records.
4. **Anchor Native American lines to the Agency and Band**: Federal BIA records (census rolls, annuity rolls, school files) are organized by **BIA Agency** and **Tribe/Band**, not U.S. county.

## Worked Example (Anonymized Irish Migration Link)

```markdown
### Location Profile: Ballymacarbry / Kilronan, Co. Waterford
* **Primary Subject(s) & Date Range:** Patrick & Mary Brennan (fictional example) | ca. 1840 to 1868
* **Country / Sovereign Nation:** Ireland (Province of Munster)
* **Top-Level Division:** County Waterford
* **Intermediate Division:** Clonmel Poor Law Union / Ballymacarbry Dispensary District
* **Local Civil Unit:** Kilronan Civil Parish; Glenahiry Barony
* **Ecclesiastical / Community Unit:** Fourmilewater & Newcastle Catholic Parish (Diocese of Waterford & Lismore)
* **Micro-Level / Land Description:** Townland of Knockaunbrandaun
* **Boundary Changes Noted:** Clonmel PLU straddles Co. Tipperary and Co. Waterford; civil registration records indexed under Clonmel SRD.
* **Primary Repositories:** NLI Catholic Parish Registers; AskAboutIreland (Griffith's Valuation); IrishGenealogy.ie
* **Source Citation:** 1850 Griffith's Valuation, Kilronan Parish, p. 42 (synthetic citation).
```
