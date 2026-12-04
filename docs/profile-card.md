# Profile card and graph visual

Goal: an image people want to post, and that makes others ask "how do I get
mine?".

## Research

Scope and limits: two sources, both from 4 December 2026. First, the READMEs
of six existing profile tools and their star counts from the GitHub API, read
in full. Second, two web searches, of which only the result summaries were
read, not the pages. Figures from the second source (visitor counts and the
like) are therefore unchecked; read the pages before quoting them.

### What existing tools do

| Tool | Stars | Mechanic | How a user adds it |
|---|---|---|---|
| github-readme-stats | 79.8k | Stat card with a rank from S to C based on percentile; many themes | One image URL |
| lowlighter/metrics | 17.5k | Infographic with 30+ plugins and 300+ options | GitHub Action |
| github-profile-trophy | 6.7k | Trophies ranked SSS to C, plus rare SECRET trophies with hidden conditions | One image URL |
| Platane/snk | 6.2k | Animated snake eating the contribution grid | GitHub Action, daily |
| github-profile-3d-contrib | 1.8k | 3D contribution calendar, several styles | GitHub Action, daily |
| codenoid/github-roast | 761 | LLM roast of a profile | Hosted website |

### What that suggests

Sourced from the READMEs:

- **Lowest friction wins.** The most-starred tool needs one line of markdown.
- **Ranks and tiers.** Two of the top tools grade the user. The trophy README
  says of its top ranks: "You can brag."
- **Hidden achievements.** Trophy keeps the conditions of SECRET trophies
  secret on purpose.
- **Themes.** Every tool ships named themes; readme-stats had to stop accepting
  new ones because so many were submitted.
- **Dark and light.** The standard answer is two files and a `<picture>`
  element with `prefers-color-scheme`, or a transparent background.
- **Hosted endpoints are fragile.** readme-stats is no longer maintained and
  its README calls its public instance unreliable under rate limits. It now
  recommends generating a static file. A locally rendered file avoids the
  problem.

From web search summaries (pages not read):

| Finding | Source | Consequence for this card |
|---|---|---|
| A named archetype is the hook. Several tools use a small fixed set ("The Polyglot", "The Serial Starter", "The Deep Specialist"). | github-wrapped, gitdna-developer-identity, findutils GitHub Dev Card | Pick the archetype from a fixed set of about ten, so people can ask "which one are you?" |
| A label fits in a caption; a chart does not. | Wrapped teardown, theproductguys.arthakram.in | The title is the headline, the graph is the backdrop |
| People share what shows both belonging and uniqueness (optimal distinctiveness theory). | theconversation.com | Archetype is the shared part, signature combo is the unique part |
| The same input must give the same result, or a screenshot cannot be trusted or quoted. | findutils; dev.to/pranavatreya10 | The title is stored in `profile.md` and never re-rolled by render |
| Roasts land when each line fires on real data ("a repo named todo-app that died in a week"). | Same two | Each roast line must cite a fact from `facts` |
| The card is the advert: project name inside the image, PNG sized for the feed. | gitfut case study, casedistillery.com | Footer with project name; add a portrait size |
| "Design the share moment first." | uxplaybook.org | Milestone order already does this: render before summaries |
| Criticism of Wrapped: it rewards volume, and users contest labels that feel wrong. | theproductguys; Convergence journal (2026) | No volume ranking; the user can edit the title by hand |

Inference:

- All six tools in the table above count activity: commits, stars, streaks.
  None describes what a developer knows or how their skills connect. The
  archetype tools found by search also score activity. That is the open space.
- A roast spreads well but ages badly on a profile page. It suits a one-off
  post, not a permanent README.

## What makes this card different

It is semantic. It is built from a graph of what the repos are about, not from
activity counts. Card elements, in order of importance:

| Element | Source | Why it gets shared |
|---|---|---|
| Archetype title | LLM picks one archetype from a fixed set of about ten, then words the title, from `facts` | Identity label; the headline of the card |
| Constellation | Script: the user's real graph, drawn small | Unique per person; looks good at a glance |
| Signature combo | Script: the pair of entities with the highest shared weight that are each otherwise weakly connected | "The thing only I combine" |
| Top skills | Script: highest-degree entities, coloured by kind | The serious content |
| Deepest rabbit hole | Script: the densest cluster | A talking point |
| Secret badges | Script: hidden conditions, in `facts` only | Material for roast and tagline lines. Not drawn on the card: a list of badge names without context read as noise (decided 4 December 2026) |
| Name and avatar | GitHub API; both can be overridden | Ownership |
| Small footer with the project name | Fixed | How others find the tool |

No percentiles or "top X%" claims. The tool runs locally and has no data about
other users, so any such number would be invented.

### Secret badges, first ideas

Conditions live in the script and are not listed in user-facing docs.

- A language used in exactly one repo
- Ten or more repos sharing one entity
- A repo that links two otherwise unconnected clusters
- An entity that appears only in private repos (shown as "classified")

## Tones

One graph, three titles. The tone changes the title and tagline only. The
facts on the card stay the same.

| Tone | Title style | Use |
|---|---|---|
| `playful` (default) | Funny and flattering: "The Yak-Shaving Polyglot" | Profile README, social posts |
| `roast` | Teasing: "Collector of Half-Finished Side Projects" | A one-off post |
| `professional` | Plain: "Backend and ML Engineer" | CV, LinkedIn |

Roast rules, written into the skill: tease the code and the habits, never the
person; no comments on identity, employer or ability; nothing derived from
private repos. Roast is only produced when asked for with `--tone roast`.

## Card format

| Property | Value | Reason |
|---|---|---|
| Size | 1200 by 630, plus 1080 by 1350 with `--portrait` | Link-preview size for the README; portrait for social feeds |
| Formats | SVG and PNG | SVG for the README, PNG for social posts |
| Variants | One file per theme; themes come in dark and light pairs | Works with the `<picture>` pattern |
| Avatar | Embedded in the SVG as a data URI | An SVG shown through an `<img>` tag cannot load external files |
| Fonts | System font stack, or text converted to paths | Same reason: external fonts do not load |
| Override | `--avatar PATH`, `--name TEXT` | The user controls how they appear |

Snippet the render command prints for the user's README:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="ontology/out/card-midnight.svg" />
  <img alt="Skill graph profile card" src="ontology/out/card-paper.svg" />
</picture>
```

## Graph visual

The full graph as a poster. For accounts over 25 repos a plain spring layout
becomes a hairball (166 repos gave 524 nodes, 1677 links), so large accounts
get a **clustered layout** that still draws every repo and every skill: each
cluster gets its own disc sized to its nodes, the discs are packed side by
side, and an overlap pass guarantees no two nodes touch (tested). Only
repo-to-skill lines are drawn; co-occurrence lines doubled them. Nodes are
coloured by cluster, each cluster is named next to its disc, and big skills
carry their name inside the circle.
Clusters are named after their most used domain or concept.

- Nodes: entities sized by degree and coloured by kind; repos as small rings.
- Edges: opacity by weight.
- Labels: only the top entities, so the image stays readable.
- Layout: spring layout with a fixed seed. The same graph always gives the same
  image.
- Size: 2400 by 2400 for the PNG.
- Private repo nodes are drawn without a label unless `--show-private` is set.

## Themes

A theme is a JSON file: background, text colours, one colour per entity kind,
font stack. v1 ships two pairs:

| Dark | Light |
|---|---|
| `midnight` | `paper` |
| `terminal` | `blueprint` |

New themes are a JSON file and need no code.

## Accessibility

- Every SVG has a `<title>` and `<desc>` built from the facts.
- Text contrast of at least 4.5 to 1 in every shipped theme.
- Kind is never shown by colour alone: the skill list also names the kind.
