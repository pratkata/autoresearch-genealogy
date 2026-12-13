# Share Safely

Use this before sharing a prompt, GEDCOM, screenshot, issue, pull request, or exported tree.

## Redact Living People

- [ ] Remove exact birth dates, ages, addresses, occupations, activities, emails, phone numbers, workplaces, schools, and private notes for living or possibly living people unless `consent_recorded: true`.
- [ ] Replace living-person names with `Living Person A`, `Living Parent`, or similar labels.
- [ ] Remove raw genetic/DNA data, match names, and kit numbers unless explicit consent is recorded.
- [ ] Check screenshots for sidebars, tabs, filenames, and browser autofill.

## Contributor Rights, Harm Prevention, and AI Disclosure

- [ ] Check `contributed_by`, `informed_use`, `restricted`, and `limits` on family stories, photos, and documents; honor every sharing reservation.
- [ ] Remove adoption, parentage, medical, legal, and financial details unless explicitly safe to share.
- [ ] Never share known falsehoods or unverified, potentially derogatory claims.
- [ ] Weigh the emotional impact of sensitive discoveries on living relatives before sharing.
- [ ] Add an explicit AI disclosure whenever AI materially shaped, translated, or drafted narrative text (`is_ai_draft: true`), and confirm `human_verified: true`.
- [ ] Replace private family surnames with fictional names in public examples, and replace document scans with short excerpts or synthetic examples.
- [ ] Keep local denylist terms out of public files.

## Before Publishing

- [ ] Run `scripts/validate-repo` if you are contributing to this repo.
- [ ] Run `scripts/privacy-audit-repo` if you maintain `.private/anonymization-denylist.txt`.
- [ ] Run `scripts/export-redacted-vault.rb` (or equivalent redaction check) before exporting vault summaries.
- [ ] Re-open the exported file and inspect it manually.
- [ ] Ask whether the same result can be shared with less detail.

## Safe Defaults

- [ ] Share methodology before raw data.
- [ ] Share deceased-person records before living-person details.
- [ ] Share source citations before private scans.
- [ ] When unsure, do not publish the detail.


