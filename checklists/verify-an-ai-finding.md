# Verify An AI Finding

Use this before accepting any AI-suggested fact.

## Source Check

- [ ] Confirm the item starts tagged as an unverified draft (`is_ai_draft: true`, `human_verified: false`).
- [ ] Did the AI provide a source name, URL, image, or citation?
- [ ] Did you open the original or authoritative source yourself?
- [ ] Does the source actually say what the AI claims?
- [ ] Classify `source_type` as `original`, `derivative`, or `authored` (treat indexes and trees strictly as leads).
- [ ] Did you record the source in `Research_Log.md` or the person file?

## Identity Check

- [ ] Does the name match, including plausible spelling variants (`surname_variants`)?
- [ ] Do the dates fit the known life timeline and historical jurisdiction?
- [ ] Does the place fit the family geography (including smallest land unit)?
- [ ] Do spouse, parents, children, occupation, religion, or witnesses support the match?
- [ ] Could another same-name person explain the record?

## Decision

- [ ] Flip `human_verified: true` only after verifying every claim against the source; keep `is_ai_draft: true` for attribution if AI materially shaped the text.
- [ ] Assign calibrated certainty (`proven`, `probable`, `possible`, or `disproven`) with a written `reason`.
- [ ] Retain `disproven` rejections in `Research_Log.md` or hypothesis notes so duplicate searches are not repeated.
- [ ] Add a follow-up to `Open_Questions.md` if more evidence is needed.


