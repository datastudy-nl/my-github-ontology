# my-github-ontology: plan

Turn a GitHub account into a knowledge graph of what its owner actually knows,
stored as plain markdown, and render that graph as a shareable profile card and
graph visual.

Status: v1 code exists (milestones 1 to 5 done and tested; 6 to 8 written, not yet run end to end on a real account). These docs are the plan it follows.

## The idea in five lines

1. Read every repository of a GitHub user.
2. Write one markdown summary per repository: what it does and what it uses.
3. In a second pass, mark every entity in that summary as a `[[wikilink]]`.
4. Build a graph from the entities. Every link is its own markdown file.
5. Render a profile card and a graph visual (SVG and PNG) the user can share.

## Decisions

| Topic | Decision | Why |
|---|---|---|
| Primary form (v1) | Claude Code plugin | The user's Claude Code session is the LLM, so no API key and no backend to host. |
| GitHub access | Token from `GITHUB_TOKEN` or `gh auth token`. Public repos by default, private repos only with `--include-private`. | No OAuth app to register; private work is opt-in. |
| Storage | Markdown files only, plus one derived `graph.json` | Git-friendly, readable on GitHub, opens as a working graph in Obsidian. No database. |
| Entity markup | Wikilinks: `[[python]]`, `[[python\|Python 3]]` | Same idea as an `<entity>` tag, but existing tools already understand it. |
| v1 outputs | Profile card and graph visual, each as SVG and PNG | The two things a user can share. |
| Card tone | Three tones: `playful` (default), `roast`, `professional` | One graph, three audiences. |
| Output location | A local folder. The user decides what to commit. | Nothing is published without the user doing it. |
| Deterministic code | One Python script, run with `uv` | Fetching, parsing, graph building and rendering must not depend on an LLM. |

## Not in v1

Each of these is on the [roadmap](roadmap.md), with the reason it waits.

- GitHub Action that keeps the card up to date
- Interactive frontend for exploring the graph and exporting styled PNGs
- Docker image with a bring-your-own LLM API key
- MCP server
- Packaging for Codex and other agent tools
- Hosted web app with "Login with GitHub"
- Graph database

## Documents

| File | Contents |
|---|---|
| [architecture.md](architecture.md) | Plugin layout, the pipeline stage by stage, cost control, security |
| [ontology-format.md](ontology-format.md) | The on-disk format: repository, entity and link files, and `graph.json` |
| [profile-card.md](profile-card.md) | Research on what gets shared, card and graph visual design, tones, themes |
| [roadmap.md](roadmap.md) | Milestones, what comes after v1, open questions |
