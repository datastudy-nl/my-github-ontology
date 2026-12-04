---
type: repo
name: risk-radar
url: https://github.com/octo-fixture/risk-radar
visibility: public
source_sha: 3f2a9c1
pushed_at: 2026-11-20
languages: {Python: 81, Dockerfile: 19}
stars: 12
defines:
  - {slug: python, kind: language, name: Python, aliases: [py, python3], description: A general-purpose programming language.}
  - {slug: fastapi, kind: framework, name: FastAPI, description: A Python web framework for building APIs.}
  - {slug: pytorch, kind: library, name: PyTorch, description: A deep learning library.}
  - {slug: compliance, kind: domain, name: compliance, description: Meeting legal and regulatory requirements.}
  - {slug: docker, kind: tool, name: Docker, description: Container tooling.}
  - {slug: backend, kind: concept, name: backend, description: The server side of an application.}
  - {slug: machine-learning, kind: domain, name: machine learning, description: Learning models from data.}
---

# risk-radar

[[risk-radar]] is a [[backend]] service that scores contracts for [[compliance]] risk.
It is written in [[python|Python 3]] with [[fastapi|FastAPI]].
It trains models with [[pytorch|PyTorch 2]] to apply [[machine-learning]] to legal text.
The service ships as a [[docker]] image.
