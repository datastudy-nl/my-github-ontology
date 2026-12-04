---
name: render
description: Render the GitHub ontology as a shareable profile card and a graph poster, as SVG and PNG, in a chosen tone and theme. Use when the user asks to render, make or restyle their profile card or skill graph image.
argument-hint: "[--tone playful|roast|professional] [--theme NAME[,NAME]|all] [--avatar PATH] [--name TEXT] [--show-private] [--portrait] [--out DIR]"
allowed-tools: Bash(uv run *), Read
---

# Render the card and graph poster

Arguments: `$ARGUMENTS`

Rendering needs no LLM work. Run:

```
CLAUDE_PLUGIN_DATA="${CLAUDE_PLUGIN_DATA}" uv run "${CLAUDE_PLUGIN_ROOT}/scripts/mgo.py" render --out <DIR> [flags]
```

- `<DIR>` is the `--out` argument, default `./ontology`. It must contain a
  `graph.json`. If it does not, tell the user to run
  `/my-github-ontology:build` first and stop.
- Pass the user's flags through unchanged. Defaults: `--tone playful`,
  `--theme midnight,paper` (a dark and light pair).
- Themes: `midnight` (dark) and `paper` (light), `terminal` (dark) and
  `blueprint` (light), or `all`.
- `--tone roast` only when the user asked for a roast.
- Private repo names stay off every image unless `--show-private` is given.
  Before passing `--show-private`, confirm the user wants private repo names
  visible in an image they may share.
- If the `roast` or chosen tone has an empty title in `profile.md`, the card
  falls back to the archetype name. Offer to write titles with the build
  skill's step 7.

Then:

1. List the files written (`<DIR>/out/card-<theme>.svg|png`,
   `graph-<theme>.svg|png`, and `card-<theme>-portrait.*` with `--portrait`).
2. Show the `<picture>` snippet the script printed, for the profile README.
3. Say that nothing was committed: the user decides what to commit.

If the user wants to see the result, read one of the PNG files to view it.
