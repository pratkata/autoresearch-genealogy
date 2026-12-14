# Token Efficiency

How to keep autonomous research runs cheap without cutting corners on evidence. These rules apply to every prompt in `prompts/` and to any setup where several agents, threads, or sessions work on the same vault.

## One Owner Per Research Question

- Each research question (a person, a couple, a record set, a lineage claim) has exactly one owning thread or agent at a time.
- Record the owner next to the question in `Open_Questions.md` before starting work.
- If another thread finds something that belongs to a question it does not own, it adds a one-line pointer to `Research_Log.md` and leaves the question to its owner.

## Check the Vault Before Searching

Before opening a database, archive, or image collection:

1. Search `Research_Log.md` for the person, place, and collection. If the same search was already run (including a logged negative result), do not repeat it unless the inputs have changed (new spelling, new date range, newly indexed collection).
2. Check `Data_Inventory.md` and the person file's `sources` field. If a record is already transcribed, read the transcription instead of reopening the original image.
3. Check the image index (or wherever the vault records which images are read). Never reopen an image that has a transcription; after reading a new one, mark it read.
4. Only then search, and only for what is missing.

## Do Not Re-Pull Files Into Context

- Never read a large vault file whole. `Research_Log.md` grows fast; `grep -n` it for the surname, place, or collection and read only the matching entries. The same applies to GEDCOMs and long compiled sources.
- Do not re-read a file already read in the same session, and do not re-fetch a web page or database record already cited in the vault: use the citation and notes recorded there.

## Log Every Search

- Log every search in `Research_Log.md`, including negative results: collection, query terms, date range, and outcome.
- A logged negative result is what lets the next run skip that search.

## Keep Updates Short

- Progress updates and summaries are a few sentences: what was found, what it proves, what is next.
- Put detail in the vault (transcriptions, person files, the log), not in chat or status messages.
- Do not restate findings already recorded in the vault; link the file instead.

## Non-Evidence Items Get One Line

Artwork, popular or county histories without citations, family legends, and general background reading are not evidence under the Genealogical Proof Standard. Note each in one line (what it is, where it is, why it might matter) and move on. Do not summarize or analyze them unless they point to a specific record worth finding.

## Spend on What Moves the Tree

- Work closest generations first; an unproven parent blocks everything above it.
- Stop a line of inquiry when a record set is exhausted and logged, rather than rereading it with variations that add nothing.
- Prefer the transcription over the image, the index over a page by page browse, and a targeted query over a broad one, when each gives the same answer.

## Session Hygiene

- Keep `CLAUDE.md` short. It loads in every session, so every extra line is paid for every time.
- Put the whole brief in the first message: the person, the research question, the prompt, and its filled `Inputs To Replace`. Batch related questions into one message instead of a series of follow ups.
- Point to vault files by path or wikilink instead of pasting them. Point to an existing transcription instead of attaching the image again.
- Ask for targeted edits to vault files, not full rewrites, and do not ask for output to be regenerated or reformatted once it is logged.
- Ask for results without preamble or recaps.
- Clear or compact the session between research questions. Before compacting or ending, write a handoff entry in `Research_Log.md` (findings, decisions, next step) so the next session starts from the vault, not from a long chat.
- Match the model and reasoning effort to the job: a smaller model for log entries, frontmatter fixes, and citation formatting; a larger one for conflicting evidence and proof arguments.
- Disconnect tools and connectors the run does not need. Their definitions take up context in every session.

## Four-Tier Task-to-Model Routing Matrix

Route each step to the lowest-cost tier that handles it reliably without leaking private data:

| Tier | Target | Use For |
|---|---|---|
| Tier 0 (0 tokens) | Local scripts (`scripts/validate-genealogy-vault.rb`, local SQLite index, `grep`, `rtk`) | Searching `Research_Log.md`, link and privacy checks, GEDCOM diffs, conflict scans, age-window math |
| Tier 1 (Cheapest or Local) | Haiku, Gemini Flash, Free OpenAI (public only), or local Ollama | Frontmatter tagging, negative-search log entries, CSV cataloging, template scaffolding, short summaries |
| Tier 2 (Balanced) | Sonnet or Gemini Pro | Multi-record extraction drafts (`is_ai_draft: true`), correspondence drafts, code edits, test writing |
| Tier 3 (Frontier) | Opus or high-reasoning Pro | Identity disambiguation (same-name or rival-parent cases), hard paleography, conflicting evidence analysis, GPS proofs |

## Prompt Cache Preservation

- Keep the main conversation thread sticky on one model and effort level rather than switching models mid-session (switching invalidates the prompt prefix cache, multiplying input cost).
- Offload routine file lookups or grep sweeps to cheaper subagents rather than changing the main thread model.
- Keep `CLAUDE.md` short and load specialist skills or archive guides on demand instead of pinning large instructions into every session.
- Disable editor autosave hooks that mutate diagnostics mid-turn when working in long sessions, and avoid waiting near the 5-minute cache expiry window between turns.

## Output Discipline and Epistemic Rigor

Distill the highest-leverage rules without bloating system prompts (keeping `CLAUDE.md` lean so every turn does not overpay input tokens):

- **Minimal reading & terse output**: Read existing files before editing; never re-read unchanged files in the same session; skip files over 100 KB unless required (`grep` first); omit preambles, closers, and restatements; verify every file path, commit SHA, API signature, and command output before citing it.
- **Anti-hallucination & anti-acquiescence**: Explicitly separate verified source facts, user-supplied premises, and inferences. Never invent dates, citations, URLs, or verification runs. If a user assumption contradicts a primary source or lacks support, flag the conflict plainly instead of rationalizing it.
- **Avoid token-crushing JSON modes in genealogy**: Do not strip natural prose down to machine-only shorthand on GPS proof arguments, correspondence drafts, or source evaluations; reserve terse brevity for coding loops and tabular extractions.

## Two-Zone Routing and Compression Stack

Keep public coding work and private genealogy work strictly separated. Secret-free templates live in [`data/routing-templates/`](../data/routing-templates/):

1. **Private genealogy zone (`vault-private` in `data/routing-templates/omniroute-combos.json`)**:
   - Use OmniRoute's `cache-optimized` / `auto/subscription` routing restricted to trusted zero-retention subscriptions (Claude Code Pro, paid Gemini) or local Ollama.
   - Exclude free third-party tiers and disable `api.getnadir.com` (`NADIR_ROUTE_DISABLE=1`, `NADIR_ROUTE_LOG=off`).
   - Run local CLI and context tools offline (`HEADROOM_OFFLINE=1`; disable Keep-Warm pings in `token-optimizer` so idle sessions do not burn quota).
2. **Public coding zone (`coding-value` in `data/routing-templates/omniroute-combos.json`)**:
   - Maximize expiring 5-hour and weekly quotas first (`expiry-first` / `auto/thrifty`) across Claude Code Pro and Gemini/Antigravity, stepping down to Free OpenAI tiers on simple tasks.
   - Use [`Pare`](https://github.com/pratkata/Pare) structured MCP wrappers (`@paretools/git`, `@paretools/test`) selectively in public coding repos where typed JSON beats raw terminal text; skip extra coding MCPs in markdown-heavy genealogy sessions to avoid tool-schema token bloat.
   - Reserve progressive MCP code-execution adapters (`mcp-code-execution-enhanced`) only when mounting 4+ active MCP servers simultaneously.
   - Reserve lean vendor-neutral prompts (`universal/core.md`) strictly for non-Claude models routed through OmniRoute; never inject duplicate system prompts into Claude Code.

### CLI Context Compression: `ecotokens` vs. `rtk`

Pick **one** CLI hook compressor (`rtk` for Bash-only OR `ecotokens` for Bash + `Read`/`Grep`/`Glob` outline compression across Claude Code and Antigravity) — never stack both on `Bash`, and never install monolithic hook/compressor bundles (`claude-god-mode/install.sh`) that layer overlapping compressors:

- If using **`ecotokens`** inside a private genealogy vault (`data/routing-templates/ecotokens-private-vault.json`):
  1. Keep `ecotokens router off` (prevents external Jev routing calls).
  2. Register private vaults explicitly via `ecotokens router private add /path/to/genealogy-vault`.
  3. Set `ai_summary_enabled: false` (unless pointing strictly at a local Ollama instance) and keep `abbreviations_enabled: false` so historical quotes, surnames, and scholarly citations remain verbatim.
- If using **`rtk`** + offline **`headroom-ai`**, disable duplicate Bash output rewriting in other plugins so shell commands compress once cleanly.

