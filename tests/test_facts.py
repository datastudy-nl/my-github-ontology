import json


def facts(mgo, onto_dir):
    mgo.main(["graph", "--out", str(onto_dir)])
    return json.loads((onto_dir / "graph.json").read_text())["facts"]


def test_facts_values(mgo, onto_dir):
    f = facts(mgo, onto_dir)
    assert f["top_entities"][0] == "python"
    assert f["repo_count"] == 6 and f["private_repo_count"] == 1
    assert f["kind_counts"]["language"] == 5
    assert f["signature_combo"] and len(f["signature_combo"]) == 2
    assert f["deepest_cluster"] in {c for cl in f["clusters"] for c in cl["members"]}
    assert f["archetype"] in f["archetype_scores"]


def test_private_names_not_in_facts(mgo, onto_dir):
    f = facts(mgo, onto_dir)
    assert "secret-sauce" not in json.dumps(f)


def test_badges(mgo, onto_dir):
    ids = {b["id"] for b in facts(mgo, onto_dir)["badges"]}
    assert "one-off-language" in ids  # several languages appear in one repo only
    assert "classified" in ids        # go and kafka appear only in the private repo
    assert "load-bearing" not in ids  # nothing is in 10 repos


def test_facts_deterministic(mgo, onto_dir):
    assert facts(mgo, onto_dir) == facts(mgo, onto_dir)


def test_combo_skips_same_concept(mgo, onto_dir):
    # Make "machine-learning-ops" always appear next to "machine-learning": still not a combo.
    for name in ("risk-radar", "ml-notebooks"):
        p = onto_dir / "repos" / f"{name}.md"
        p.write_text(p.read_text().replace("[[machine-learning]]", "[[machine-learning]] and [[machine-learning-ops|MLOps]]"))
    combo = facts(mgo, onto_dir)["signature_combo"]
    assert not (set(combo[0].split("-")) & set(combo[1].split("-")))
