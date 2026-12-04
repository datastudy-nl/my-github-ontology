import json

from conftest import FIXTURE


def run(mgo, *args):
    mgo.main([str(a) for a in args])


def test_graph_builds_files(mgo, onto_dir, capsys):
    run(mgo, "graph", "--out", onto_dir)
    report = json.loads(capsys.readouterr().out)
    assert report["repos"] == 6 and report["undefined_entities"] == []
    gj = json.loads((onto_dir / "graph.json").read_text())
    ids = {n["id"]: n for n in gj["nodes"]}
    assert ids["python"]["kind"] == "language" and ids["python"]["repo_count"] == 4
    assert ids["secret-sauce"]["visibility"] == "private"
    # One file per entity and per edge
    assert len(list((onto_dir / "entities").glob("*.md"))) == report["entities"]
    assert len(list((onto_dir / "links").glob("*.md"))) == len(gj["edges"]) == report["links"]


def test_alias_resolves(mgo, onto_dir, capsys):
    # postgres is an alias of postgresql
    p = onto_dir / "repos" / "dotfiles.md"
    p.write_text(p.read_text().replace("installs [[docker]]", "installs [[docker]], [[postgres]]"))
    run(mgo, "graph", "--out", onto_dir)
    gj = json.loads((onto_dir / "graph.json").read_text())
    assert "postgres" not in {n["id"] for n in gj["nodes"]}
    assert {"source": "dotfiles", "target": "postgresql", "relation": "uses", "weight": 1} in gj["edges"]


def test_link_file_format(mgo, onto_dir):
    run(mgo, "graph", "--out", onto_dir)
    meta, body = mgo.read_md(onto_dir / "links" / "pytorch--risk-radar.md")
    assert meta == {"type": "link", "source": "risk-radar", "target": "pytorch", "relation": "uses",
                    "weight": 1, "enriched": False}
    assert 'From [[risk-radar]]: "It trains models with [[pytorch|PyTorch 2]]' in body
    # Domain entities get is-about, concepts implements
    assert mgo.read_md(onto_dir / "links" / "compliance--risk-radar.md")[0]["relation"] == "is-about"
    assert mgo.read_md(onto_dir / "links" / "backend--risk-radar.md")[0]["relation"] == "implements"


def test_cooccurrence_threshold(mgo, onto_dir):
    run(mgo, "graph", "--out", onto_dir)
    # python and docker share 3 repos -> link; lua and shell share 1 -> no link
    meta, _ = mgo.read_md(onto_dir / "links" / "docker--python.md")
    assert meta["relation"] == "co-occurs" and meta["weight"] == 3
    assert not (onto_dir / "links" / "lua--shell.md").exists()


def test_entity_backlinks(mgo, onto_dir):
    run(mgo, "graph", "--out", onto_dir)
    meta, body = mgo.read_md(onto_dir / "entities" / "docker.md")
    assert meta["kind"] == "tool"
    assert "## Used in\n\n- [[dotfiles]]\n- [[policy-bot]]\n- [[risk-radar]]" in body


def test_enriched_notes_survive_and_add_edges_once(mgo, onto_dir):
    run(mgo, "graph", "--out", onto_dir)
    p = onto_dir / "links" / "docker--python.md"
    meta, body = mgo.read_md(p)
    meta["enriched"] = True
    body = body.replace("(Empty in a stub.)", "Both power the [[kafka]] pipeline.")
    mgo.write_md(p, meta, body)
    run(mgo, "graph", "--out", onto_dir)
    meta, body = mgo.read_md(p)
    assert meta["enriched"] is True and "[[kafka]] pipeline" in body
    stub = onto_dir / "links" / "docker--kafka.md"
    smeta, _ = mgo.read_md(stub)
    assert smeta["origin"] == "notes" and smeta["relation"] == "related"
    # A notes stub never adds further edges, so the process ends
    smeta["enriched"] = True
    mgo.write_md(stub, smeta, "# x\n\n## Notes\n\n[[react]] too.")
    run(mgo, "graph", "--out", onto_dir)
    assert not (onto_dir / "links" / "kafka--react.md").exists()


def test_graph_is_idempotent(mgo, onto_dir, capsys):
    run(mgo, "graph", "--out", onto_dir)
    first = (onto_dir / "graph.json").read_text()
    capsys.readouterr()
    run(mgo, "graph", "--out", onto_dir)
    report = json.loads(capsys.readouterr().out)
    assert report["entity_files_written"] == 0 and report["link_files_written"] == 0
    assert (onto_dir / "graph.json").read_text() == first


def test_stale_stub_removed(mgo, onto_dir):
    run(mgo, "graph", "--out", onto_dir)
    assert (onto_dir / "links" / "dotfiles--neovim.md").exists()
    p = onto_dir / "repos" / "dotfiles.md"
    p.write_text(p.read_text().replace("It sets up [[neovim]] with a config written in [[lua]].", ""))
    run(mgo, "graph", "--out", onto_dir)
    assert not (onto_dir / "links" / "dotfiles--neovim.md").exists()


def test_merge(mgo, onto_dir, capsys):
    p = onto_dir / "repos" / "dotfiles.md"
    p.write_text(p.read_text().replace("installs [[docker]]", "installs [[docker-cli|the Docker CLI]]"))
    run(mgo, "graph", "--out", onto_dir)
    assert (onto_dir / "entities" / "docker-cli.md").exists()
    run(mgo, "merge", "--out", onto_dir, "docker-cli", "docker")
    assert "[[docker|the Docker CLI]]" in p.read_text()
    assert not (onto_dir / "entities" / "docker-cli.md").exists()
    assert "docker-cli" in mgo.read_md(onto_dir / "entities" / "docker.md")[0]["aliases"]
    run(mgo, "graph", "--out", onto_dir)
    assert not (onto_dir / "entities" / "docker-cli.md").exists()


def test_undefined_entity_reported(mgo, onto_dir, capsys):
    p = onto_dir / "repos" / "dotfiles.md"
    p.write_text(p.read_text().replace("[[shell]] scripts", "[[shell]] scripts and [[tmux]]"))
    run(mgo, "graph", "--out", onto_dir)
    report = json.loads(capsys.readouterr().out)
    assert report["undefined_entities"] == ["tmux"]


def test_status_and_placeholder(mgo, onto_dir, capsys):
    mgo.write_md(onto_dir / "repos" / "new-one.md", {"type": "repo", "name": "new-one"},
                 f"# new-one\n\n{mgo.SUMMARY_PLACEHOLDER}")
    run(mgo, "status", "--out", onto_dir)
    st = json.loads(capsys.readouterr().out)
    assert [x["slug"] for x in st["summarise"]] == ["new-one"]
    assert len(st["done"]) == 6


def test_fixture_untouched():
    # Tests work on copies; the fixture folder itself holds only source files.
    assert not (FIXTURE / "graph.json").exists()
    assert not (FIXTURE / "links").exists()
