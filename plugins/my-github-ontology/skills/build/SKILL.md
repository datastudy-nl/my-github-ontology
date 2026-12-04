---
name: build
description: Build or update the markdown knowledge graph of a GitHub user's repositories (repo summaries, entities, links, graph.json, profile titles). Use when the user asks to build, update or refresh their GitHub ontology, skill graph or profile card data.
argument-hint: "[username] [--include-private] [--include-forks] [--include-archived] [--limit N] [--out DIR]"
allowed-tools: Bash(uv run *), Read, Edit, Write, Agent
---

# Build the GitHub ontology

Arguments: `$ARGUMENTS`

Run every script command as:

```
CLAUDE_PLUGIN_DATA="${CLAUDE_PLUGIN_DATA}" uv run "${CLAUDE_PLUGIN_ROOT}/scripts/mgo.py" <command> --out <DIR> ...
```

Call that `mgo` below. `<DIR>` is the `--out` argument, default `./ontology`.
If `uv` is missing, stop and tell the user to install it
(`curl -LsSf https://astral.sh/uv/install.sh | sh` or `brew install uv`).

Division of work: the script does every count, fetch and file write except the
prose. You and the `repo-analyst` agents write prose only. Never type a number
or statistic into a file yourself; numbers come from the script.

Never commit, push or publish anything. The output stays in `<DIR>`.

## 1. Discover

Run `mgo discover [username] [flags]`, passing through `--include-private`,
`--include-forks`, `--include-archived` and `--limit N` if given. Without a
username the script uses the owner of the GitHub token (`GITHUB_TOKEN` or
`gh auth token`). Never print, write or pass the token anywhere.

Show the user the table summary: repo count, and how many are `new`, `changed`,
`summarise`, `annotate`, `unchanged`.

**Confirm before any LLM work.** Ask the user to go ahead, stating how many
repos need a summary and an annotation. If more than 30 repos need work and no
`--limit` was given, recommend `--limit 30` (most recently pushed first) and
ask. Stop if they decline.

## 2. Prepare digests

Run `mgo prepare`. It fetches a size-capped digest per new or changed repo
(file tree, README, manifests, languages; secret files excluded), and writes a
skeleton `repos/<slug>.md` with frontmatter and a placeholder. Its JSON output
lists `slug`, `digest` and `repo_file` per repo.

Then run `mgo status` to get the full to-do list: `summarise` (placeholder still
present) and `annotate` (summary without wikilinks). This also picks up work
left from an interrupted run.

## 3. Summarise (parallel)

For each repo in `summarise`, spawn the `my-github-ontology:repo-analyst`
agent with this prompt:

```
MODE: summarise
DIGEST: <digest path>
REPO FILE: <repo_file path>
```

Run them in parallel, in batches of at most 8 at a time. A repo with no digest
path in `status` needs `mgo prepare <slug>` first.

## 4. Annotate (one at a time, in order)

Annotation runs **sequentially** so each repo sees the entities the previous
one created. For each repo in `annotate` (re-run `mgo status` after step 3):

1. Run `mgo registry` to get the current entity registry.
2. Spawn `my-github-ontology:repo-analyst` with:

   ```
   MODE: annotate
   REPO FILE: <repo_file path>
   ENTITY REGISTRY:
   <the registry output, verbatim>
   ```

3. Wait for it to finish before the next repo.

## 5. Build the graph

Run `mgo graph`. Read its JSON report:

- `near_duplicates`: pairs that may be one concept under two names. For each
  pair that really is the same thing, run `mgo merge <alias> <canonical>`
  (keep the more common, more standard slug). Leave pairs that differ
  (`java` and `javascript`). Then run `mgo graph` again.
- `undefined_entities`: wikilinks with no definition. For each, open the
  entity file `entities/<slug>.md`, set `kind` (one of language, framework,
  library, tool, platform, domain, concept), a proper `name`, remove
  `undefined: true`, and replace the placeholder description with one neutral
  sentence. Or merge it into an existing entity. Then run `mgo graph` again.
- `pending_summary` should be empty. If not, go back to step 3 for those.

## 6. Enrich the heaviest links

Run `mgo links --top 30`. It lists the heaviest link files that have no prose
yet, with their evidence. For each, edit the file: under `## Notes`, replace
`(Empty in a stub.)` with 1 to 3 sentences on how the two are connected in this
user's work, based only on the evidence. You may wikilink other entities that
are already in the registry. Set `enriched: true` in the frontmatter. Do not
change any other part of the file.

Run `mgo graph` once more. Link files created by notes prose are stubs; do not
enrich them, so the process ends.

## 7. Profile titles

Run `mgo facts`. Using only those facts, write `profile.md` (keep its
frontmatter). Base all three titles on the computed `archetype_name`; the
title is a sharper, more personal wording of that archetype. Format exactly:

```
## playful
title: <3 to 6 words>
tagline: <one sentence, max 80 characters>

## roast
title: <3 to 6 words>
tagline: <one sentence, max 80 characters>

## professional
title: <role-style title, 2 to 6 words>
tagline: <one sentence, max 80 characters>
```

Rules:
- `playful`: funny and flattering. `professional`: plain, fit for a CV.
- `roast`: tease the code and the habits, never the person. No comments on
  identity, employer, appearance or ability. Every roast line must rest on a
  fact from `facts`. Use nothing from private repos.
- Do not invent numbers. If the tagline cites a number, it must appear in
  `facts`.
- If `profile.md` already has titles the user wrote, ask before replacing them.

## 8. Finish

Tell the user, briefly:
1. What was built: repo, entity and link counts from the last `graph` report.
2. Where it is: `<DIR>`, which opens as an Obsidian vault.
3. Next step: run `/my-github-ontology:render` to make the card and poster.
