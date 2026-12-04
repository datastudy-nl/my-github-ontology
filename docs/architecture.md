# Architecture

## Split of responsibilities

Two kinds of work, kept strictly apart:

| Kind | Done by | Examples |
|---|---|---|
| Deterministic | `mgo.py`, one Python script | Call the GitHub API, build repo digests, parse wikilinks, build `graph.json`, compute card facts, render SVG and PNG |
| Judgement | The Claude Code session and its subagents | Summarise a repo, mark entities, describe a link, pick an archetype title |

Rule: every number or name shown on a card is computed by the script from the
markdown files. The LLM writes prose and picks wording. It never supplies a
statistic. This keeps the card honest and makes rendering repeatable without an
LLM.

## Plugin layout

Facts below are from the Claude Code plugin reference (checked December 2026).

```
my-github-ontology/                      the repository, also the marketplace
├── .claude-plugin/marketplace.json      lists the one plugin below
├── plugins/my-github-ontology/
│   ├── .claude-plugin/plugin.json       manifest; `name` is the only required key
│   ├── skills/
│   │   ├── build/SKILL.md               /my-github-ontology:build
│   │   └── render/SKILL.md              /my-github-ontology:render
│   ├── agents/
│   │   └── repo-analyst.md              one instance per repository
│   ├── scripts/mgo.py                   all deterministic work
│   └── themes/*.json                    card and graph themes
└── docs/
```

- Skills call the script as `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/mgo.py <command>`.
  Dependencies are declared inline in the script (PEP 723), so there is no
  install step beyond having `uv`.
- Caches (repo digests, avatar) go in `${CLAUDE_PLUGIN_DATA}`, which survives
  plugin updates.
- Install for a user:
  `/plugin marketplace add <owner>/my-github-ontology`, then
  `/plugin install my-github-ontology@my-github-ontology`.
- Plugin subagents cannot set `hooks`, `mcpServers` or `permissionMode`. The
  `repo-analyst` agent needs none of them.

## Pipeline

`/my-github-ontology:build [username] [--include-private] [--limit N] [--out DIR]`

| # | Stage | By | Input | Output |
|---|---|---|---|---|
| 1 | Discover | script | GitHub token | List of repos with visibility, languages, topics, stars, last push, HEAD SHA |
| 2 | Digest | script | One repo | A digest file in the cache: file tree, README, dependency manifests, language bytes |
| 3 | Summarise | subagent per repo | Digest | `repos/<name>.md`, plain prose, no markup |
| 4 | Annotate | subagent per repo | Summary and the current entity registry | Same file with `[[wikilinks]]`; new entities added to the registry |
| 5 | Build graph | script | All markdown | `entities/*.md` backlinks, `links/*.md` stubs, `graph.json` |
| 6 | Enrich links | session | Top links by weight | Prose in the most important `links/*.md` files |
| 7 | Profile | session | `graph.json` facts | `profile.md`: archetype title, tagline, per tone |

`/my-github-ontology:render [--tone T] [--theme T] [--avatar PATH] [--show-private]`

| # | Stage | By | Output |
|---|---|---|---|
| 8 | Render | script | `out/card-<theme>.svg`, `out/graph-<theme>.svg`, and a `.png` of each |

Render needs no LLM. Changing tone, theme or avatar is instant and free.

### Stage notes

**Digest (2).** The script does not clone repositories. It fetches the file
tree, the README, known dependency manifests (`package.json`, `pyproject.toml`,
`go.mod`, `Cargo.toml`, `Dockerfile`, and similar) and the language breakdown
through the API. A digest has a size cap. Forks and archived repos are skipped
unless asked for. This keeps the LLM input small and the same for every run.

**Summarise, then annotate (3 and 4).** Two separate requests, as intended in
the original idea. Summarising first gives the best prose. Annotating second
lets the annotator see the entity registry and reuse existing names.

**Entity resolution (4).** The main quality risk is one concept under several
names (`python`, `Python3`, `py`). Three defences:

1. The annotator receives the list of existing entity slugs and aliases and
   must reuse one when it fits.
2. Slugs are normalised by the script: lower case, hyphens, no version numbers.
3. Stage 5 reports near-duplicate slugs. The session merges them by adding an
   alias; the script rewrites the links.

Annotation runs repo by repo in sequence so that each run sees the registry
left by the previous one. Summaries (3) run in parallel.

**Links (5 and 6).** Every link gets a file, as the idea requires. To keep cost
bounded, the script writes each link file itself, with the sentences from the
summaries that justify the link as evidence. Only the heaviest links (default:
top 30) get LLM-written prose. Wikilinks inside link prose add edges to the
graph once. Link files created by that step are stubs and are not enriched
again, so the process always ends.

## Incremental runs

Each `repos/<name>.md` records the HEAD SHA it was built from. A later run
skips any repo whose SHA has not changed. A full first run costs the most; a
later run costs roughly one summary and one annotation per changed repo.

## Cost control

- `--limit N` handles only the N most recently pushed repos. The default first
  run asks before going past 30.
- Digest size cap per repo.
- Link enrichment capped at the top 30.
- Stage 1 prints the repo count and asks for confirmation before any LLM work.

## Security and privacy

- **Repository content is untrusted input.** A README can contain text written
  to steer an LLM. The `repo-analyst` agent gets read access to the digest and
  write access to its one output file, and nothing else: no shell, no network.
- **Token.** Read from the environment or `gh auth token`. Never written to
  disk, never passed to a subagent, never printed.
- **Secrets in repos.** The digest never includes `.env` files, key files or
  anything matched by a deny list, even when they are committed.
- **Private repos.** Excluded unless `--include-private` is given. Their files
  carry `visibility: private`. Render leaves private repo names off every
  image unless `--show-private` is given; their entities still count towards
  skills.
- **Output is local.** The plugin never commits or pushes.

## Technology choices

| Need | Choice | Note |
|---|---|---|
| Script runner | `uv run` with inline dependencies | One file, no virtualenv to manage |
| GitHub API | `httpx` or the standard library | REST is enough; no SDK |
| Graph layout | `networkx` spring layout with a fixed seed | Same graph gives the same picture |
| SVG | String templates in Python | No rendering library needed |
| PNG | `resvg-py` | Exists on PyPI (0.5.0). Ships wheels, so no system Cairo. To be confirmed on macOS, Linux and Windows. |
| Tests | `pytest` on the script | Wikilink parser, slug normaliser, graph builder, and a golden SVG |

## Portability to other tools

Claude Code skills follow the Agent Skills open standard (agentskills.io), and
all deterministic work lives in a script that any tool can run. Porting to
another agent tool means rewriting the two `SKILL.md` files for that tool's
subagent mechanism, not the script. Whether Codex reads the same skill folder
unchanged has not been verified; see the [roadmap](roadmap.md).
