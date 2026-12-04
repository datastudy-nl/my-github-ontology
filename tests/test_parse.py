import pytest


@pytest.mark.parametrize("text,slug", [
    ("Python", "python"),
    ("Python 3", "python"),
    ("python3", "python"),
    ("Python-3.11", "python"),
    ("PyTorch 2", "pytorch"),
    ("node v20", "node"),
    ("Node.js", "node-js"),
    ("GitHub Actions", "github-actions"),
    ("machine learning", "machine-learning"),
    ("C++", "cpp"),
    ("C#", "csharp"),
    ("web3", "web3"),
    ("S3", "s3"),
    ("k8s", "k8s"),
    ("HTML5", "html"),
    ("Vue 3", "vue"),
    ("  --weird__name--  ", "weird-name"),
])
def test_slugify(mgo, text, slug):
    assert mgo.slugify(text) == slug


def test_wikilinks_basic(mgo):
    text = "[[project-x]] uses [[machine-learning]] in a [[python]] [[backend]]. It trains with [[pytorch|PyTorch 2]]."
    assert mgo.parse_wikilinks(text) == [
        ("project-x", "project-x"), ("machine-learning", "machine-learning"),
        ("python", "python"), ("backend", "backend"), ("pytorch", "PyTorch 2"),
    ]


def test_wikilinks_normalise_and_escape(mgo):
    # Inside a markdown table the pipe is escaped; headings after # are dropped.
    assert mgo.parse_wikilinks(r"| [[Python 3\|Python]] | [[fastapi#routing]] |") == [
        ("python", "Python"), ("fastapi", "fastapi")]


def test_wikilinks_ignore_broken(mgo):
    assert mgo.parse_wikilinks("[[not closed and [single] and [[]]") == []


def test_strip_wikilinks(mgo):
    assert mgo.strip_wikilinks("A [[python|Python 3]] [[backend]].") == "A Python 3 backend."


def test_split_sentences(mgo):
    body = "# title\n\n[[a]] is good. It uses [[node-js|Node.js]] and [[b]].\nThird one!"
    assert mgo.split_sentences(body) == [
        "[[a]] is good.", "It uses [[node-js|Node.js]] and [[b]].", "Third one!"]


def test_frontmatter_roundtrip(mgo, tmp_path):
    p = tmp_path / "x.md"
    mgo.write_md(p, {"type": "repo", "languages": {"Python": 81}}, "# x\n\nbody")
    meta, body = mgo.read_md(p)
    assert meta == {"type": "repo", "languages": {"Python": 81}}
    assert body.strip() == "# x\n\nbody"
    assert mgo.write_md(p, meta, body) is False  # unchanged content is not rewritten


def test_near_duplicates(mgo):
    pairs = mgo.near_duplicates(["react", "reactjs", "python", "postgres", "postgresql", "kubernetes", "kubernetis"])
    assert ("react", "reactjs") in pairs
    assert ("kubernetes", "kubernetis") in pairs
    assert all("python" not in p for p in pairs)
