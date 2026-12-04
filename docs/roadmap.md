# Roadmap

## v1: the Claude Code plugin

Each milestone ends with something that can be run and checked.

| # | Milestone | Done when |
|---|---|---|
| 1 | Script skeleton and discovery | `mgo.py discover` lists a user's repos; private repos appear only with `--include-private` |
| 2 | Digest | `mgo.py digest <repo>` writes a capped digest; secret files are excluded (tested) |
| 3 | Format and graph builder | Given hand-written markdown, `mgo.py graph` produces `graph.json`, entity backlinks and link stubs; parser and slug tests pass |
| 4 | Card and graph render | `mgo.py render` turns a fixture `graph.json` into SVG and PNG; golden-file test passes |
| 5 | Plugin shell | Plugin installs from the repo's marketplace; `/my-github-ontology:render` works on the fixture |
| 6 | Build skill | `/my-github-ontology:build` runs stages 1 to 7 on a real account with `--limit 5` |
| 7 | Entity resolution and incremental runs | A second run skips unchanged repos; near-duplicate entities are reported and merged |
| 8 | Tones, themes, badges | Three tones, four themes, first secret badges |
| 9 | Release | README with an example card, licence, install instructions |

Milestones 1 to 4 need no LLM. Build and test them first with fixtures: the
visual is what people will judge, and it can be finished before any summary is
generated.

## After v1

In suggested order.

| Item | What | Why it waits |
|---|---|---|
| GitHub Action | Scheduled workflow that runs the plugin headless and commits the new card | Decided: after v1. The official `anthropics/claude-code-action` accepts an API key or a subscription OAuth token and can install a plugin from a marketplace, so the path exists. |
| Interactive frontend | A local page to explore the graph, pick a theme, override the avatar and export PNGs | Not chosen for v1. `graph.json` is already the data it needs. |
| Docker and bring-your-own key | `docker run` with an LLM endpoint and key, for people without Claude Code | Needs an LLM client layer the plugin does not need. The script is reused unchanged. |
| MCP server | Expose the ontology (search entities, read links) to any MCP client | Useful once people have ontologies to query. |
| Other agent tools | Packaging for Codex and others | The skill format is an open standard, but subagent fan-out differs per tool. |
| Hosted web app | "Login with GitHub" in a browser | Requires hosting, an OAuth app and paying for LLM use. |

## Open questions

Decisions still needed, with the default the plan assumes.

| # | Question | Default assumed |
|---|---|---|
| 1 | Licence | MIT |
| 2 | Include repos the user contributed to but does not own, and organisation repos? | Owned repos only |
| 3 | Include forks and archived repos? | Skip both unless a flag is given |
| 4 | How deep should a digest go: manifests and README only, or also a sample of source files? | Manifests and README; revisit if summaries are too shallow |
| 5 | Should the plugin offer to commit the card to the profile repo? | No. Output is local; the user commits. |
| 6 | Default cap on repos for a first run | Ask before going past 30 |

## To verify before building

- `resvg-py` renders the card correctly on macOS, Linux and Windows, including
  embedded avatars and the chosen fonts.
- A marketplace can list a plugin at the repository root. If so, the
  `plugins/my-github-ontology/` nesting can be dropped.
- How many subagents a build skill can run in parallel in practice, and what a
  30-repo run costs.
- Whether Codex loads an Agent Skills folder unchanged.
- The web-search findings in [profile-card.md](profile-card.md): only result
  summaries were read. Read the pages before relying on any figure.
- The fixed set of archetypes: about ten names, each with the graph condition
  that selects it.
