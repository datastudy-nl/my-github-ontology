# Contributing

Thanks for helping. Bug reports, new themes, and fixes are all welcome.

## Set up

Needs [uv](https://docs.astral.sh/uv/) and Python 3.12+.

```
git clone https://github.com/datastudy-nl/my-github-ontology
cd my-github-ontology
uv sync
uv run pytest
```

To try the plugin in Claude Code from your checkout:

```
claude --plugin-dir plugins/my-github-ontology
```

## Where things live

| Path | What |
|---|---|
| `plugins/my-github-ontology/scripts/mgo.py` | The script: discovery, digests, graph building, rendering |
| `plugins/my-github-ontology/skills/` | The `build` and `render` skills Claude follows |
| `plugins/my-github-ontology/agents/` | The repo-analyst subagent |
| `plugins/my-github-ontology/themes/` | Card and poster themes (JSON) |
| `tests/fixtures/ontology/` | A hand-written ontology the tests render |
| `docs/` | Architecture, file format, card design, roadmap |

Read [docs/architecture.md](docs/architecture.md) before larger changes.

## Rules of the project

- **Numbers come from the script, never the LLM.** Anything shown on the card
  must be computed by `mgo.py` from the markdown.
- **Private stays private.** Private repo names must never reach an image
  unless the user passes `--show-private`. Secret files must never reach a
  digest. Add a test when you touch either.
- **The script stays standalone.** It declares its dependencies inline
  (PEP 723) and runs with `uv run`. Keep the inline list and the `dev` group in
  `pyproject.toml` in step.

## Making a change

1. Open an issue first for anything bigger than a small fix, so we can agree
   on the approach.
2. Branch from `main`, keep the change focused, and add or update tests.
3. Run `uv run pytest`. If you changed the visuals on purpose, regenerate the
   golden files with `UPDATE_GOLDEN=1 uv run pytest` and check the new SVGs in
   `tests/golden/` by eye before committing them.
4. Open a pull request that says what changed and why. For visual changes,
   attach a before and after image.

## Adding a theme

Copy one of the files in `plugins/my-github-ontology/themes/`, change the
colours, and render the fixture with it:

```
cp -r tests/fixtures/ontology /tmp/mgo-fixture
uv run plugins/my-github-ontology/scripts/mgo.py graph  --out /tmp/mgo-fixture
uv run plugins/my-github-ontology/scripts/mgo.py render --out /tmp/mgo-fixture --theme <name>
```

Check that text stays readable on both the card and the poster.

## Conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).
