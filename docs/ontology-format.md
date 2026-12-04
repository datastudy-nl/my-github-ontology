# Ontology format

The ontology is a folder of markdown files. It is the source of truth.
`graph.json` is derived from it and can be rebuilt at any time.

## Folder

```
<out>/                     default: ./ontology
├── profile.md             archetype titles and taglines, one per tone
├── repos/<repo>.md        one per repository
├── entities/<slug>.md     one per entity
├── links/<a>--<b>.md      one per link
├── graph.json             derived
└── out/                   rendered SVG and PNG files
```

The folder opens directly as an Obsidian vault. Wikilinks resolve because the
link target is the file name of the entity.

## Wikilinks

```markdown
[[project-x]] uses [[machine-learning]] in a [[python]] [[backend]].
It trains models with [[pytorch|PyTorch 2]].
```

- `[[slug]]` links to `entities/<slug>.md` or `repos/<slug>.md`.
- `[[slug|shown text]]` keeps the original wording in the sentence.
- Slugs: lower case, words joined by hyphens, no version numbers.
- A repository is also a node. Its slug is the repository name.

## Repository file

`repos/project-x.md`

```markdown
---
type: repo
name: project-x
url: https://github.com/<user>/project-x
visibility: public        # or private
source_sha: 3f2a9c1       # HEAD at the time of the summary
pushed_at: 2026-11-20
languages: {Python: 81, Dockerfile: 19}   # percent of bytes, from the API
stars: 12
---

# project-x

[[project-x]] is a [[backend]] service that ...
```

The body is the summary from stage 3 with the wikilinks from stage 4. It aims
to name every dependency and every concept the project relies on.

## Entity file

`entities/python.md`

```markdown
---
type: entity
kind: language       # see the list below
name: Python
aliases: [py, python3]
---

# Python

One or two sentences on what this is, written once by the annotator.

## Used in

- [[project-x]]
- [[other-repo]]
```

The "Used in" list is written by the script in stage 5.

Entity kinds, a fixed list so the visuals can colour by kind:

| Kind | Examples |
|---|---|
| `language` | Python, TypeScript |
| `framework` | FastAPI, React |
| `library` | pandas, zod |
| `tool` | Docker, pytest, GitHub Actions |
| `platform` | AWS, Vercel, PostgreSQL |
| `domain` | machine learning, fintech, compliance |
| `concept` | backend, event sourcing, RAG |

## Link file

`links/project-x--pytorch.md`. The two slugs are in alphabetical order, so each
pair has exactly one file.

```markdown
---
type: link
source: project-x
target: pytorch
relation: uses          # see the list below
weight: 3               # number of evidence sentences
enriched: false         # true once stage 6 has written prose
---

# project-x and pytorch

## Evidence

- From [[project-x]]: "It trains models with [[pytorch|PyTorch 2]]."

## Notes

(Empty in a stub. Stage 6 writes prose here for the heaviest links. That prose
may contain wikilinks, which add edges to the graph.)
```

Two kinds of link:

| Link | Created when | `relation` |
|---|---|---|
| Repo to entity | The repo summary mentions the entity | `uses`, `implements`, `is-about` |
| Entity to entity | Two entities appear in the same repo summary | `co-occurs`; weight is the number of shared repos |

Entity to entity links are written only when the weight is 2 or more.
Otherwise the file count grows with the square of the entity count.

## graph.json

```json
{
  "generated_at": "2026-12-04T10:00:00Z",
  "user": {"login": "<user>", "name": "<name>"},
  "nodes": [
    {"id": "python", "type": "entity", "kind": "language", "label": "Python", "degree": 14},
    {"id": "project-x", "type": "repo", "visibility": "public", "degree": 9}
  ],
  "edges": [
    {"source": "project-x", "target": "python", "relation": "uses", "weight": 2}
  ],
  "facts": {
    "top_entities": ["python", "docker", "fastapi"],
    "kind_counts": {"language": 6, "framework": 9},
    "signature_combo": ["compliance", "pytorch"],
    "deepest_cluster": "machine-learning",
    "repo_count": 34
  }
}
```

`facts` holds everything a card may show. See [profile-card.md](profile-card.md)
for how each fact is computed.

## profile.md

```markdown
---
type: profile
login: <user>
---

## playful
title: The Yak-Shaving Polyglot
tagline: Six languages, one Dockerfile to rule them all.

## roast
title: ...
tagline: ...

## professional
title: Backend and ML Engineer
tagline: ...
```

Written by the session in stage 7 from `facts`. The user can edit it by hand;
render reads whatever is there.
