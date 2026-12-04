import pytest

REPO = {"name": "demo", "url": "https://github.com/u/demo", "description": "d",
        "topics": ["x"], "stars": 1, "pushed_at": "2026-01-01"}


@pytest.mark.parametrize("path", [
    ".env", "config/.env.production", "deploy/id_rsa", "certs/server.pem", "keys/api.key",
    ".npmrc", "infra/terraform.tfstate", "app/credentials.json", "secrets.yaml",
    "gcp/service-account-prod.json", ".git-credentials", "prod.tfvars",
])
def test_denied(mgo, path):
    assert mgo.is_denied(path)


@pytest.mark.parametrize("path", ["README.md", "src/env.py", "package.json", "docs/keys.md"])
def test_not_denied(mgo, path):
    assert not mgo.is_denied(path)


def test_digest_excludes_secret_files(mgo):
    tree = ["README.md", ".env", "src/app.py", "id_rsa", "node_modules/x/index.js", "certs/a.pem"]
    text = mgo.build_digest(REPO, tree, "# Demo", {"package.json": "{}"}, {"Python": 3, "Shell": 1})
    assert "src/app.py" in text
    for bad in (".env", "id_rsa", "a.pem", "node_modules"):
        assert bad not in text
    assert "Python 75%" in text and "untrusted" in text


def test_digest_is_capped(mgo):
    tree = [f"src/f{i}.py" for i in range(5000)]
    text = mgo.build_digest(REPO, tree, "x" * 100_000, {f"m{i}": "y" * 10_000 for i in range(10)}, {})
    assert len(text) <= mgo.DIGEST_CAP + 100


def test_manifest_paths(mgo):
    tree = ["package.json", "api/pyproject.toml", "a/b/go.mod", ".env", ".github/workflows/ci.yml",
            "Dockerfile", "src/main.py"]
    picked = mgo.manifest_paths(tree)
    assert picked[:2] == ["package.json", "Dockerfile"]
    assert "api/pyproject.toml" in picked and ".github/workflows/ci.yml" in picked
    assert "a/b/go.mod" not in picked and ".env" not in picked
