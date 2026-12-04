---
type: repo
name: policy-bot
url: https://github.com/octo-fixture/policy-bot
visibility: public
source_sha: a1b2c3d
pushed_at: 2026-10-02
languages: {Python: 100}
stars: 4
defines:
  - {slug: llm, kind: concept, name: LLM, aliases: [large-language-model], description: A large language model.}
  - {slug: rag, kind: concept, name: RAG, description: Retrieval-augmented generation.}
  - {slug: postgresql, kind: platform, name: PostgreSQL, aliases: [postgres], description: A relational database.}
---

# policy-bot

[[policy-bot]] answers questions about internal [[compliance]] policies.
It uses an [[llm]] with [[rag]] over documents stored in [[postgresql|Postgres]].
The bot is a [[python]] [[backend]] built on [[fastapi]] and runs in [[docker]].
