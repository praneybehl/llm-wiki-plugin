# Changelog

All notable changes to this plugin are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Lexical wiki search now keeps non-ASCII letters and digits instead of discarding them. This works for page and section search without changing the embedding model.

## [4.0.1] - 2026-10-29

### Fixed

- Deploy button: the form asks for the dimensions and metric of a new Vectorize index and gives no default. `server/package.json` now shows guidance on the form (`384` dimensions, `cosine` metric) and for the KV namespace, R2 bucket and `ADMIN_TOKEN`. The server README and the hosted wiki guide describe the form fields that need input. A full test deploy with the button passed: resource creation, the `ADMIN_TOKEN` prompt, the build, `/setup` sign-in, import and hybrid search.
- Correct the 4.0.0 claim that the button needs no input other than `ADMIN_TOKEN`: a new Vectorize index also needs the two values above.
- Tests read the server and CLI versions from their constants.

## [4.0.0] - 2026-10-29

Major release: the Paperclip companion is removed. Local wikis, scripts and command flags need no migration.

### Added

- Optional hosted wiki in `server/`: one Cloudflare Worker that the "Deploy to Cloudflare" button deploys with one secret (`ADMIN_TOKEN`) and no manual step. Each wiki is one SQLite Durable Object. One deployment can hold many wikis. Optional R2, Vectorize and Workers AI bindings degrade without errors when absent.
- Atomic commits with `create`, `edit`, `append`, `put`, `delete` and `move` operations, per-page revisions, author labels, diffs and revert. `edit` applies on a newer page when its text still occurs once; `append` never conflicts; other conflicts return HTTP 409 with the current revision and a diff.
- Hosted hybrid search: SQLite FTS5 BM25 plus Workers AI `@cf/baai/bge-small-en-v1.5` vectors in Vectorize, fused with RRF (`k=60`), with `type`, `tag` and `since` filters, the `wiki_search.py --json` row shape, backlinks and top-linked modes. Embeddings run in batches through Durable Object alarms.
- Server ports of structural lint, graph extraction, graph queries, graph lint and stats that update on each commit.
- MCP server at `/mcp` (Streamable HTTP) with eight tools: `wiki_overview`, `wiki_read`, `wiki_search`, `wiki_commit`, `wiki_history`, `wiki_graph`, `wiki_lint` and `wiki_raw`. JSON API at `/api/v1`.
- Per-agent bearer tokens with `read`, `write`, `raw:write` and `admin` scopes, stored as SHA-256 hashes. OAuth on the same Worker with dynamic client registration, client ID metadata documents and owner approval through `ADMIN_TOKEN` or a one-time pairing code.
- Web UI: `/setup` for wikis, tokens, pairing codes, decision settings and MCP configuration for each client; a read-only reader at `/ui/<wiki>/` with folder tree, search, rendered pages, backlinks, history, diffs and review flags.
- Raw source storage in R2 with SHA-256 integrity, immutable uploads and range reads.
- `scripts/wiki_remote.py` (Python standard library only): `login`, `status`, `stats`, wiki and token administration, pairing codes, resumable `import` with dry run and SHA-256 verification, pull-only mirror with optional Git commits, `export`, raw file commands, search, read, commit, history, graph, lint, review, settings and `mcp-config` for Claude Code, Codex, Cursor, Gemini CLI, OpenCode, OMP, Pi and generic clients.
- Optional decision layer, off by default: `scripts/wiki_decide.py` and server checks for a search relevance gate (D1), graph evidence check (D2), contradiction screen (D3), ingest shortlist (D4) and untrusted-text screen (D5). Backends: local Liquid `d1-2B` through `llama-server`, TypeSafe Jev, OpenRouter, Liquid API and, on the server, Jev on Workers AI. Read paths fail open; write checks only add review flags. `wiki_search.py --decide` and `wiki_graph_lint.py --decide` are opt-in; output without the flag is unchanged.
- Shared `assets/decision-questions.json` question templates, synthetic decision evals in `eval/decisions/`, and CLI tests in `eval/remote/`.
- `/wiki:migrate` command and `/wiki:init --hosted <url>`.
- Documentation: hosted wiki guide (deploy, first run, tokens, OAuth, MCP set-up for each agent, migration, pull mirror, Free and Paid plan limits, costs, security), decision models guide, skill references `hosted-mode.md` and `decision-models.md`, and the v4 upgrade guide.
- CI: server type check and tests, remote CLI and decision tests, and an equality check for the two copies of the decision questions.

### Changed

- The skill has a "Backends" section: a wiki is a local folder or a hosted URL. The agent selects the backend from the user's instructions, calls `wiki_overview` first in hosted mode, makes surgical changes with `edit` operations, adds log and index lines with `append`, and reads the page again and retries after a conflict.
- Ingest, query and lint references show the local form and the hosted form of each step once. The agent-memory reference has a hosted-wiki stanza; the retrieval reference describes hosted search.
- `/wiki:query`, `/wiki:ingest`, `/wiki:lint`, `/wiki:stats`, `/wiki:graph` and `/wiki:upgrade` describe hosted mode. `/wiki:learn` and `/wiki:evolve` stay local and can run on a pull mirror.
- Local mode is unchanged. Existing wikis, scripts and command flags need no migration.

### Removed

- The Paperclip companion (`integrations/paperclip/`, `paperclip-plugin-llm-wiki`), its CI workflow and its documentation. Its frontmatter, BM25, lint and stats code moved into `server/src/core/`. The npm package was never live on the registry, so no registry action is necessary. Users who need Paperclip can stay on v3.2.x.

## [3.2.0] - 2026-09-13

### Added
- Complete bounded evolution loop with persistent training evidence and patterns, multi-file proposals, retained failed attempts, validation-only selection, independent final testing and optional cross-agent transfer. Invalid model-authored patches are retained as rejections without aborting the remaining cycle.
- Nine host adapters (Claude, Codex, Cursor, Gemini, OpenCode, Pi, OMP, Hermes and OpenClaw) with neutral skill provisioning, durable interrupted tool traces and explicitly nullable usage; calibrated semantic judging, source-quotation checks, artifact tasks, and shared call/time/cost accounting across every role.
- Pre-request inference reservations in a bounded first-party API runner, with conservative model-context/output ceilings, Decimal accounting, no retry after uncertain responses, and expiring reviewed prices. CLI runners reject hard-USD configurations before inference.
- Ground semantic verdicts in exact factual-source or saved-artifact quotations, including changed artifacts without an explicit assertion. Artifact state does not establish the truth of newly authored claims.
- Task-cluster confidence intervals and paired randomization analysis, plus a 16-task public-project study covering real ingestion, index/log updates, graph compilation and hybrid-search execution.
- Portable skill/evidence bundles with SHA-256 verification; prepared runtime provisioning, disabled ONNX telemetry side effects and detached subprocess cleanup. Completed write-boundary violations retain evidence and score zero without ending the remaining isolated comparisons; runner/protocol failures still stop the run.
- Version 2 example suites and full-cycle regression tests. Fictional evaluation data lives under `eval/evolution/pilot/`, outside the installed skill, to avoid supplying answer keys to inference.

- Optional `/wiki:learn` workflow for immutable observed task experience, cited source/concept patterns, root-cause hypotheses, applicability and counterexamples.
- `/wiki:evolve` and stdlib `wiki_evolve.py` for evidence-linked whole-skill proposals and new skills, complete baseline/candidate snapshots, fixed-corpus paired evaluation, retained rejected attempts, explicit apply and rollback, whole-skill drift checks and interrupted-transition recovery.
- A provider-neutral JSON runner contract, optional authenticated Claude Code query adapter, and a 20-task fictional query pilot covering citations, current/historical decisions, contradictions, multi-source answers and abstention. No model improvement is claimed without a measured trial.
- Retained legacy version 1 regression gates; the new version 2 loop selects on validation only and reserves final tests for reporting. Both preserve failed attempts and reject malformed outputs and timeouts.
- Idempotent experience/pattern templates and experiment-archive guidance, an optional upgrade schema marker, end-to-end lifecycle tests and PR CI for Python and documentation.

### Changed

- Credit the WikiSkill paper in the README and documentation, mapping the adopted methodology to implementation choices and published validation limits.
- Main plugin/skill version is 3.2.0: additive and backward-compatible, so no Markdown or CLI migration is required. Experience capture, skill editing and paid inference are never started by upgrade.
- Keep `.evolution/` snapshots out of normal search, lint, statistics and graph extraction. Preserve searchable lessons and trial summaries in existing wiki page types.
- Paperclip companion `paperclip-plugin-llm-wiki` v0.5.3 adds matching archive exclusions in search, health and page reading. Its package README records publication status.
- Update command reference, agent workflows, site navigation, upgrade guide, contributor checks, manifest descriptions and machine-readable documentation. Handle documentation pages without a git modification timestamp during local builds.

## [3.1.1] - 2026-09-04

### Fixed

- **Path-qualified wikilinks are now resolved instead of being reported broken.** `wiki_lint.py`, `wiki_graph_extract.py`, `wiki_search.py`, and `wiki_stats.py` each compared raw wikilink text against page slugs, where a slug is the bare filename stem — so `[[entities/kalman-filter]]`, a very common authoring form, matched nothing. The failures were silent and each misled differently: lint reported every such link as broken *and*, because inbound edges were keyed the same way, reported well-referenced pages as orphans; `wiki_graph_extract` emitted no `mentions` edge for them at all; `wiki_search --backlinks` missed them and `--top-linked` split one page's count across the bare and qualified forms; `wiki_stats` understated hubs. Measured on one 55-page wiki: 142 of 153 reported broken links were false, 15 of 16 orphans were false, and 126 of 308 mention edges were missing from the graph. Links are now normalized (display alias, heading anchor, `.md` suffix) before comparison. A directory prefix is treated as a **constraint**, not decoration — a qualified link resolves only if that exact path exists, with no fall back to a bare-stem match, because falling back would let `[[raw/foo]]` bind to `sources/foo.md`, a real collision wherever source pages are named after the raw file they summarize. `wiki_stats` is a documented exception: it counts popularity rather than adjudicating correctness, so it reduces to the stem and does not verify resolution.
- Preserve unresolved targets in `wiki_search --backlinks` and `--top-linked`, so broken-link reports remain available while valid path-qualified links collapse to their page slug.
- Adds `skills/llm-wiki/scripts/test_link_resolution.py` — stdlib-only, no test framework, run directly. 48 cases across all four resolvers, including guard cases that fail if the path constraint is relaxed.

## [3.1.0] - 2026-09-03

### Changed

- Make personal global wikis a first-class setup alongside project wikis, and resolve every command against the configured wiki instead of assuming the current project's `wiki/` directory.
- Publish the Paperclip companion as `paperclip-plugin-llm-wiki` v0.5.2.

## [3.0.0] - 2026-07-20

### Changed

- Replace OpenAI-compatible HTTP embeddings with local FastEmbed `BAAI/bge-small-en-v1.5` embeddings stored in sqlite-vec.
- Make local hybrid section retrieval the default and retain `--no-embed` as the dependency-free BM25 escape hatch.
- Keep the Paperclip worker lexical-only while preserving byte-for-byte parity with Python `--no-embed`; its documentation now distinguishes that surface from the default Python hybrid path.
- Declare pinned FastEmbed and sqlite-vec dependencies through PEP 723 for isolated `uv run --script` execution.
- Add `setup_wiki.py` as the mandatory init/upgrade runtime gate: it installs pinned FastEmbed 0.8.0, sqlite-vec 0.1.9, and PyYAML 6.0.3, caches the local model, builds the parse cache, synchronizes every wiki section, and emits a machine-readable readiness report.
- Give graph lint and extraction their own pinned PyYAML PEP 723 metadata so every dependency-bearing agent tool runs reproducibly through `uv run --script`.
- Bump the Paperclip companion, `paperclip-plugin-llm-wiki` v0.5.1, for its updated v3 local-retrieval agent setup guidance.
- Replace provider consent, credential, endpoint, and cache-marker setup with local model-download and index-build guidance.
- Add an idempotent v3 upgrade marker; existing Markdown needs no migration and legacy `embeddings.jsonl` caches are ignored.
- Make initialization and upgrade fail closed when `uv` or runtime setup is unavailable instead of reporting a partially ready wiki.

### Fixed

- Persist content-hashed section vectors in `wiki/.wiki-cache/embeddings.sqlite`, re-embedding only changed sections and removing deleted sections.
- Rebuild derived vectors automatically when the model, dimension, or vector schema changes.
- Apply the cosine metric consistently to filtered and unfiltered vector queries, and reject low-similarity semantic candidates before RRF to avoid false-positive answers on out-of-domain questions.
- Fall back to valid lexical JSON on missing dependencies, model failures, or sqlite-vec load failures without exposing exception details.
- Cover index reuse, incremental updates, deletions, filter-scoped vector search, dimension rebuilds, and lexical fallback with focused regressions.


## [2.0.7] - 2026-07-20

### Fixed

- Require `--approve-embedding-build` before a new or switched provider can upload canonical sections, then persist a provider-fingerprint approval marker after success.
- Permit later same-provider searches to embed only new or changed sections without repeated approval, including one-section wikis where every current section changed.
- Add regressions for deferred first builds, provider switches, marker persistence, and same-provider incremental updates.
- Persist only a SHA-256 provider fingerprint in cache version 3; custom endpoint URLs, embedded credentials, and signed query tokens are never written to new rows. Version 2 caches are treated as legacy and require an approved delete/rebuild so previously persisted raw endpoints are removed.
- Redact backend failure details from CLI fallback warnings so credential-bearing endpoint URLs and provider response bodies cannot leak to stderr.

## [2.0.6] - 2026-07-20

### Fixed

- Detect legacy embedding caches before hybrid retrieval and fall back to lexical with an explicit approve/delete/rebuild instruction instead of silently resending every canonical section.
- Stamp new vector rows with cache version and provider metadata; add a subprocess regression proving legacy caches remain untouched without approval.

## [2.0.5] - 2026-07-20

### Fixed

- Bind cached section vectors to the approved provider identity, normalized endpoint, model, and text. Switching providers can no longer reuse vectors produced elsewhere under the same model name.
- Add cross-provider cache and URL-normalization regression tests.

## [2.0.4] - 2026-07-20

### Fixed

- Bind embedding consent to the selected provider: `openai` is pinned to the OpenAI endpoint and key, while `custom` requires its own endpoint and model and never inherits OpenAI configuration.
- Add mismatch regression coverage so mixed OpenAI/custom environment variables cannot redirect text or reuse an unapproved credential.

## [2.0.3] - 2026-07-20

### Fixed

- Persisted retrieval consent is now enforced by `wiki_search.py`: only `Embedding mode: openai | custom` can activate provider calls. `undecided`, `lexical`, `deferred`, or a missing mode stay local even when `OPENAI_API_KEY` is present.
- Setup, command, and public documentation now disclose ongoing hybrid data use and cost: every hybrid query sends query text, the first vector build sends canonical sections, and later searches send new or changed sections missing cached vectors.


## [2.0.2] - 2026-07-20

### Changed

- Init, upgrade, and query commands now run an explicit retrieval setup interview covering local BM25, OpenAI hybrid, custom compatible endpoints, first-build timing, graph usage, and agent integration.
- Setup guidance distinguishes environment configuration, successful API validation, and a fully built wiki embedding cache. It never treats a present key as proof of validity and requires approval before the first billable embedding request.
- New wiki schemas record an explicit embedding mode and validation state without storing secrets.

## [2.0.1] - 2026-07-20

### Fixed

- Exclude a top-level `raw/` directory from Python and Paperclip search, lint, stats, and graph compilation. This supports wikis that keep immutable raw sources inside the wiki root without allowing raw documents to pollute canonical page retrieval or graph output.

## [2.0.0] — 2026-07-20

### Added

- **Section-level retrieval with structured evidence.** `wiki_search.py` now ranks ATX-heading sections by default, emits `--json` evidence rows with heading paths, snippets, source metadata, and neighbors, and retains the prior whole-page behavior behind `--granularity page`.
- **Incremental retrieval cache.** `--cache` stores content-hashed parse results under `wiki/.wiki-cache/`; cold, warm, and uncached searches return byte-identical JSON.
- **Opt-in hybrid retrieval.** OpenAI-compatible embedding endpoints activate semantic ranking fused with BM25 through reciprocal rank fusion. Embedding vectors are cached locally; backend failures fall back to lexical search without failing the command.
- **Retrieval evaluation harness.** `eval/retrieval/` ships a 20-page corpus, 32 exact/paraphrase/filter/negative queries, recall/MRR/false-positive metrics, a section-vs-page regression gate, and cache-invariance checks.
- **Documentation website.** A [VitePress](https://vitepress.dev) site under `docs/` — nine guides with fuzzy full-text local search and Mermaid diagrams — builds to `docs/.vitepress/dist` and deploys to GitHub Pages through a dedicated Actions workflow (`.github/workflows/deploy-docs.yml`).
- **SEO and agent discovery.** Every guide ships unique descriptions, canonical URLs, Open Graph/Twitter cards, schema.org JSON-LD, and permissive crawl directives. The Pages artifact includes a sitemap, `robots.txt`, `llms.txt`, and a 1200×630 social preview; natural-language FAQs and tuned fuzzy/prefix search improve human and AI retrieval.
- **Paperclip integration.** `paperclip-plugin-llm-wiki` v0.5.0 provides a three-column wiki workspace, sidebar launcher, setup walkthrough, quick switcher, backlinks panel, issue-context tab, dashboard health, and the agent-callable `wiki.query` tool. The integration remains read-only; agents maintain canonical Markdown through the skill.
- **Paperclip design and verification assets.** `integrations/paperclip/SPEC.md` and `FEASIBILITY.md` document the design and SDK validation. The Paperclip CI job installs pinned dependencies, typechecks, tests, builds, and checks the publish package.

### Changed

- **Paperclip retrieval parity.** The TypeScript port now performs section-level BM25, returns heading/snippet evidence, de-duplicates issue-context results by page, and stays synchronized with Python through generated parity fixtures.
- **Paperclip workspace.** The former single-column browser is now a URL-driven Reader with a folder tree, metadata rail, stable heading links, syntax highlighting, recent pages, and per-page URLs. Setup and `verifySetup` close the loop between plugin install and agent-side skill configuration.
- **Idempotent v2 upgrade.** `/wiki:upgrade` and `init_wiki.py --upgrade` create `wiki/.wiki-cache/.gitignore` and surface the new `## Retrieval` schema section without changing existing page content.
- Agent documentation now records verified bundled-script support across all listed agents, including OMP.

### Notes for upgraders

- Pull v2.0.0 and run `/wiki:upgrade` (or `python skills/llm-wiki/scripts/init_wiki.py . --upgrade`), then approve the `## Retrieval` addition to `wiki/SCHEMA.md`. Existing pages need no content migration.
- Hybrid embeddings remain opt-in. Without embedding environment variables, search stays stdlib-only lexical BM25.
- The Paperclip plugin pins `@paperclipai/plugin-sdk` at `2026.428.0`; its calver SDK should be upgraded deliberately and revalidated against upstream source.

## [0.3.0] — 2026-04-25

### Added

- **Optional graph layer.** Pages can now declare typed `graph:` metadata in frontmatter (`node_id`, `node_type`, `aliases`, `relationships[]` with `predicate`, `object`, `source`, `evidence`, `confidence`, `status`). A bundled extractor compiles the wiki into `wiki/graph/`: `nodes.jsonl`, `edges.jsonl`, `graph.sqlite`, `graph.graphml`. Markdown remains canonical — the graph can be deleted and rebuilt at any time. Typed semantic edges require an explicit source-page slug and evidence quote; the extractor never invents them.
- **Three new scripts** (require PyYAML; existing scripts remain stdlib-only):
  - `wiki_graph_extract.py` — compile pages → `nodes.jsonl`, `edges.jsonl`, `graph.sqlite`, `graph.graphml`. Emits typed edges from frontmatter, low-confidence `mentions` edges from body wikilinks, `sourced_from` edges from frontmatter `sources:` lists, and `summarizes_raw` edges from source-page `raw:` fields. Output is deterministic and sorted.
  - `wiki_graph_lint.py` — validate typed edges against `wiki/graph/ontology.yaml`: unknown predicates, missing evidence, broken object refs, alias collisions, invalid `confidence`/`status`, broken `contradicts`/`supersedes`.
  - `wiki_graph_query.py` — `neighbors`, `edges`, `path`, `facts` queries against `graph.sqlite`. Returns structured rows with source slug, confidence/status, evidence snippet, and page path.
- **Graph templates.** `init_wiki.py` now seeds `wiki/graph/ontology.yaml` (starter ontology with implicit + typed predicates), `wiki/graph/README.md` (canonical-vs-generated explainer), and `wiki/graph/.gitignore` (ignores `graph.sqlite` and `graph.graphml` by default). The wiki's top-level `SCHEMA.md` template now documents the optional `graph:` frontmatter, lint cadence for the graph layer, and the generated-artifact tracking policy.
- **`/wiki:graph <action>` slash command.** Dispatches to `extract`, `lint`, `neighbors`, `edges`, `path`, or `facts`. The `/wiki:ingest`, `/wiki:lint`, and `/wiki:query` commands now wire the graph step in conditionally — only when `wiki/graph/ontology.yaml` exists.
- **`/wiki:upgrade` slash command and `init_wiki.py --upgrade` flag.** Brings a wiki bootstrapped under v0.2.0 up to v0.3.0 conventions. Adds the missing `wiki/graph/` files idempotently and surfaces SCHEMA.md sections that need to be merged by hand. Never overwrites SCHEMA.md — the schema is co-evolved with the user; the slash command walks them through each addition with `str_replace` and per-section approval.
- **`references/graph-workflow.md`.** Full reference for the graph layer: ontology format, frontmatter schema, when to add a typed edge vs a plain wikilink, the extract/lint/query loop, the generated-artifact policy, and anti-patterns.

### Changed

- `wiki_lint.py`, `wiki_search.py`, and `wiki_stats.py` now skip the `wiki/graph/` directory the same way they skip `wiki/indexes/` — generated artifacts and the ontology don't pollute structural lint or search ranking.
- `references/architecture.md`, `references/ingest-workflow.md`, `references/query-workflow.md`, and `references/lint-workflow.md` now document the optional graph layer alongside the original three layers/operations.

### Notes for upgraders

- **From an older Claude Code install:** run `/plugin marketplace update` then `/plugin install llm-wiki@llm-wiki` to pull v0.3.0.
- **Upgrading an existing wiki:** the easiest path is `/wiki:upgrade` — it runs `python skills/llm-wiki/scripts/init_wiki.py . --upgrade`, idempotently adds the `wiki/graph/` files, and walks you through the SCHEMA.md additions interactively (one section at a time, per-edit approval; SCHEMA.md is never overwritten silently). The CLI version of the same: `python skills/llm-wiki/scripts/init_wiki.py . --upgrade`.
- **Pre-graph wikis remain fully valid.** The graph layer is opt-in. The new lint/extract/query scripts no-op when `wiki/graph/ontology.yaml` is absent; the existing scripts and slash commands behave identically when no page carries `graph:` metadata.
- **Refreshing other-agent installs:** `npx skills update llm-wiki`, or re-run the original `npx skills add praneybehl/llm-wiki-plugin -a <agent>` command.
- The graph scripts require PyYAML (`pip install pyyaml`). The existing four scripts are still stdlib-only.

## [0.2.0] — 2026-04-15

### Added

- Documented multi-agent installation. The `llm-wiki` skill is agentskills.io-format and installs into Codex, Cursor, Gemini CLI, OpenCode, OpenClaw, Pi Agent, and Hermes Agent via `npx skills add` (or manual symlink for runtimes outside the `skills` CLI registry). README now includes a per-agent install table with the exact `--agent` flag, invocation pattern, and script-execution caveats. OpenCode reads `.claude/skills/` directly, so Claude Code users don't need a second install. The `/wiki:*` slash commands and marketplace manifest remain Claude Code-only.
- Agent-memory integration during init. `/wiki:init` now proposes adding a canonical LLM Wiki stanza to the project's agent-memory file so the running agent remembers the wiki in future sessions without being re-told. The target file is agent-aware: `CLAUDE.md` for Claude Code, `AGENTS.md` for Codex / Cursor / OpenCode / Pi / OpenClaw, `GEMINI.md` for Gemini CLI, with `AGENTS.md` as the safe default for multi-agent projects. Full workflow, canonical stanza, three-line short variant, and the "never write without consent" protocol are in the new `references/agent-memory-integration.md`.

### Notes for upgraders

- Existing Claude Code installs pick up this release via `/plugin marketplace update` followed by `/plugin install llm-wiki@llm-wiki` (Claude Code detects the new version in the marketplace entry).
- Existing `npx skills add` installs for other agents can be refreshed with `npx skills update llm-wiki` or by running the same `npx skills add praneybehl/llm-wiki-plugin -a <agent>` command again.
- No wiki-format or schema changes; existing wikis keep working unchanged.

## [0.1.0] — 2026-04-15

Initial release.

### Added

- `llm-wiki` skill implementing Andrej Karpathy's LLM Wiki pattern as a Claude Code skill, with progressive-disclosure references for architecture, ingest workflow, query workflow, lint workflow, page conventions, and the scaling playbook.
- Five slash commands: `/wiki:init` (bootstrap a wiki in the current project), `/wiki:ingest` (process a new source), `/wiki:query` (answer a question with citations), `/wiki:lint` (structural and semantic health check), `/wiki:stats` (size, link density, and scaling thresholds).
- Four bundled Python scripts (stdlib only, Python 3.10+): `init_wiki.py`, `wiki_search.py` (BM25 with frontmatter filters, backlinks, and hub finding), `wiki_lint.py` (orphans, broken links, oversized pages, frontmatter validation, stale pages, page suggestions), `wiki_stats.py` (size and shape report with scaling-threshold recommendations).
- Templates for `SCHEMA.md`, `index.md`, `log.md`, and a generic page — copied into the user's wiki on bootstrap and then evolved under their editing.
- Marketplace manifest (`.claude-plugin/marketplace.json`) so the repo doubles as a single-plugin marketplace, installable via `/plugin marketplace add praneybehl/llm-wiki-plugin`.

### Scalability design

- Atomic page sizing enforced by lint (400-line soft cap, 800-line hard cap).
- Sharded indexes pattern documented and supported by `wiki_stats.py` threshold detection (triggers at ~150 pages or 300 index lines).
- YAML frontmatter required on every page so `wiki_search.py` can filter without reading bodies.
- Index-first navigation discipline documented in the query workflow; BM25 search as explicit fallback.
- Surgical `str_replace` edits over rewrites to keep ingest token-cheap and diffs clean.
- Chunked source ingestion guidance for large PDFs, transcripts, and long articles.

[2.0.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.0
[Unreleased]: https://github.com/praneybehl/llm-wiki-plugin/compare/v4.0.1...HEAD
[4.0.1]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v4.0.1
[4.0.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v4.0.0
[3.2.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v3.2.0
[3.1.1]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v3.1.1
[3.1.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v3.1.0
[3.0.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v3.0.0
[2.0.7]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.7
[2.0.6]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.6
[2.0.5]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.5
[2.0.4]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.4
[2.0.3]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.3
[2.0.2]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.2
[2.0.1]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v2.0.1
[0.3.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v0.3.0
[0.2.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v0.2.0
[0.1.0]: https://github.com/praneybehl/llm-wiki-plugin/releases/tag/v0.1.0
