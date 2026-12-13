# Source Hierarchy

When genealogical sources disagree, use this hierarchy to determine which source is more likely correct.

If you want the shorter beginner version first, read [What Counts As Proof](../guides/plain-language/what-counts-as-proof.md).

## Two Separate Dimensions: Source Type and Information Quality

To avoid conflating a record's container with its informant's knowledge, classify every item on two axes before weighing it:

### 1. Source Type (`source_type`)

- **`original`**: Original records or unaltered faithful reproductions created at or near the event (digitized vital certificates, original census schedules, parish registers, wills, deeds, military service files).
- **`derivative`**: Indexes, abstracts, transcriptions, compiled county histories ("mug books"), newspaper extracts, and published or online family trees. Treat derivatives strictly as **leads** to locate original records, never as standalone proof.
- **`authored`**: Family stories, oral histories, compiled narratives, and written genealogical proof arguments.

### 2. Information Quality (Informant Knowledge)

- **Primary Information**: Reported by someone with firsthand, direct knowledge of the event (a parent registering a birth, a groom signing a marriage register).
- **Secondary Information**: Reported later from memory or hearsay (a relative supplying birth details on a death certificate decades later).
- **Indeterminate Information**: Informant is unknown or unrecorded (many census lines, unsigned compilations).

An original record can contain secondary information (a real death certificate reporting a parent's birthplace from hearsay), and a derivative copy can carry primary information once verified against the original image.

## Reliability Tiers (When Weighing Evidence)

### Tier 1: Original Sources with Primary or Contemporaneous Information

- Vital records (birth, marriage, death certificates)
- Church registers (baptism, confirmation, marriage, burial)
- Military records (enlistment, discharge, service records)
- Immigration records (ship manifests, naturalization petitions)
- Census records (original enumeration sheets)
- Court records (probate, land, wills)
- Tax records and property records

**Why most reliable**: Created by an official or authorized person, usually close to the time of the event. The informant was often a direct participant.

**Caveat**: Even original sources contain errors. A delayed birth certificate filed 60 years later reflects secondary memory. A census taker may misspell a surname. Always note informant knowledge and time elapsed since the event.

### Tier 2: Derivative Compilations (Leads Only Until Verified)

- Newspaper articles (obituaries, wedding announcements, biographical sketches)
- Published genealogies and county histories ("mug books")
- Compiled indexes (FamilySearch indexes, cemetery transcription projects)
- Historical society publications and digitized abstracts

**Why less reliable**: Copying, indexing, and typesetting introduce errors. Obituaries frequently misstate ages and kinships. Always trace a derivative lead back to the underlying `original` record before raising confidence.

**Obituary workflow note**: Treat obituaries as clue-rich derivative leads, not final proof. A structured obituary research workflow, such as the [FinalNotes Obituary Research Guide](https://www.finalnotes.page/obituary-research-guide/), can help extract names, dates, relationships, service details, and follow-up searches before validating those claims against `original` records.

**Caveat**: Well-cited historical articles are useful roadmaps, but each citation still requires direct verification.

### Tier 3: Authored Narratives & Unverified Trees (Working Leads Only)

- User-contributed family trees (Ancestry, Geni, WikiTree, MyHeritage)
- Oral history, family stories, and photo captions
- Family tree software exports from unknown compilers
- Forum posts and genealogy blog entries

**Why least reliable**: Multiple layers of interpretation separate these from the original event. User-contributed trees copy unverified claims from one another. Oral history conflates, compresses, and embellishes across generations.

**Caveat**: Authored stories and oral histories are valuable clues for where to search and which family names to test, never standalone evidence.

## When Sources Conflict: Decision Framework

1. **Distinguish original from derivative first.** Prefer `original` records over `derivative` abstracts and `authored` stories.
2. **Compare information quality and independence**, considering:
   - **Proximity to the event**: A contemporaneous record outweighs one created decades later.
   - **Informant knowledge**: Firsthand participants outweigh distant informants.
   - **Independence**: Two trees copying the same index count as one derivative chain, not two independent sources.
   - **Corroboration**: Does an independent record support one account over the other?
3. **If you still cannot resolve the conflict**:
   - Document both versions in the person file under `## Data Discrepancies`.
   - Note which source you consider more likely correct and why (`certainty` + `reason`).
   - Create an Open Question entry if the discrepancy is significant.
   - Do NOT silently choose one version.

## The Two Independent Sources Standard

**Rule of thumb**: A genealogical claim should be supported by at least two independent sources before it is considered established.

"Independent" means the sources were created separately, not derived from each other. Two Ancestry trees that copied the same unverified data count as one source, not two.

**When one source is sufficient**:
- A primary source with no contradicting evidence (e.g., a birth certificate with a clear date)
- A well-documented secondary source (e.g., a peer-reviewed genealogy journal article)

**When more than two sources are needed**:
- Conflicting primary sources (rare but possible)
- Claims that significantly change the family tree structure
- Ethnic or religious identity assignments based on circumstantial evidence

## Common Genealogy Source Traps

- **Ancestry hints**: These are algorithmic matches, not verified connections. Always review the original record.
- **Geni tree merges**: Geni's collaborative model means anyone can edit anyone's tree. Edits may introduce errors.
- **"Same name, same dates" fallacy**: Two people with the same name born in the same year are not necessarily the same person, especially with common names.
- **Transcription errors propagating**: One misread date on a headstone gets transcribed into Find a Grave, then copied into Ancestry trees, then cited by dozens of researchers, giving a false impression of consensus.
- **Census age rounding**: People often rounded their ages on census forms. An age of "30" in 1900 does not necessarily mean birth year 1870.
