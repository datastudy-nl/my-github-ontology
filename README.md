# my-github-ontology

Turn a GitHub account into a knowledge graph of what its owner actually knows,
stored as plain markdown, and render it as a shareable profile card and graph
poster.

![Example card, built from the test fixture](docs/img/example-card.png)

It is a Claude Code plugin: your Claude Code session does the reading and
writing, so there is no API key and no server. Every number on the card is
computed by a script from the markdown, never by the LLM.

## Install

Needs [Claude Code](https://claude.com/claude-code) and [uv](https://docs.astral.sh/uv/).

```
/plugin marketplace add datastudy-nl/my-github-ontology
/plugin install my-github-ontology@my-github-ontology
```

GitHub access uses `GITHUB_TOKEN`, or `gh auth token` if the GitHub CLI is
logged in.

## Use

```
/my-github-ontology:build              # your own public repos
/my-github-ontology:build --limit 10   # only the 10 most recently pushed
/my-github-ontology:render             # card + poster, dark and light
/my-github-ontology:render --tone professional --theme all --portrait
```

Output goes to `./ontology`. Nothing is committed or published for you.

```
ontology/
├── profile.md          titles and taglines per tone (edit freely)
├── repos/*.md          one summary per repo, with [[wikilinks]]
├── entities/*.md       one file per skill, tool, domain, concept
├── links/*.md          one file per link, with evidence
├── graph.json          derived; rebuilt by every build
└── out/                card-<theme>.svg|png, graph-<theme>.svg|png
```

The folder opens as an Obsidian vault. Add the card to your profile README:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="ontology/out/card-midnight.svg" />
  <img alt="Skill graph profile card" src="ontology/out/card-paper.svg" />
</picture>
```

### Options

| Build | |
|---|---|
| `[username]` | Another user's public repos (default: the token's owner) |
| `--include-private` | Your private repos too. Their names stay off images unless `--show-private` |
| `--include-forks`, `--include-archived` | Skipped by default |
| `--limit N` | Only the N most recently pushed repos |
| `--out DIR` | Ontology folder (default `./ontology`) |

| Render | |
|---|---|
| `--tone` | `playful` (default), `roast`, `professional` |
| `--theme` | `midnight`, `paper`, `terminal`, `blueprint`, a comma list, or `all` |
| `--avatar PATH`, `--name TEXT` | Override the GitHub avatar and name |
| `--portrait` | Also render 1080×1350 for social feeds |
| `--show-private` | Show private repo names |

A rebuild only re-reads repos whose HEAD commit changed.

## Develop

The script runs on its own, without Claude Code:

```
uv run plugins/my-github-ontology/scripts/mgo.py --help
uv run plugins/my-github-ontology/scripts/mgo.py graph  --out tests/fixtures/ontology-copy
uv run plugins/my-github-ontology/scripts/mgo.py render --out tests/fixtures/ontology-copy
uv run pytest
UPDATE_GOLDEN=1 uv run pytest     # after an intended visual change
```

Load the plugin from a checkout with `claude --plugin-dir plugins/my-github-ontology`.

The plan and format are in [docs/](docs/README.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues privately, as described in [SECURITY.md](SECURITY.md).

## Licence

MIT
