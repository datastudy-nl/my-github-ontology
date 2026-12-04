import json
import os
import re
from pathlib import Path

import pytest

GOLDEN = Path(__file__).parent / "golden"


def rel_lum(hexc):
    h = hexc.lstrip("#")
    vals = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        vals.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def contrast(a, b):
    la, lb = sorted((rel_lum(a), rel_lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def themes(mgo):
    return sorted(p.stem for p in mgo.THEMES_DIR.glob("*.json"))


def test_four_themes_in_pairs(mgo):
    names = themes(mgo)
    assert names == ["blueprint", "midnight", "paper", "terminal"]
    for n in names:
        t = mgo.load_theme(n)
        pair = mgo.load_theme(t["pair"])
        assert pair["pair"] == n and pair["mode"] != t["mode"]
        assert set(t["kinds"]) == set(mgo.KINDS)


@pytest.mark.parametrize("name", ["blueprint", "midnight", "paper", "terminal"])
def test_text_contrast(mgo, name):
    t = mgo.load_theme(name)
    for bg in ("background", "background2", "panel"):
        for fg in ("text", "muted"):
            assert contrast(t[fg], t[bg]) >= 4.5, (name, fg, bg, round(contrast(t[fg], t[bg]), 2))


@pytest.fixture
def rendered(mgo, onto_dir):
    mgo.main(["graph", "--out", str(onto_dir)])
    mgo.main(["render", "--out", str(onto_dir), "--theme", "all", "--portrait", "--no-avatar"])
    return onto_dir / "out"


def test_render_outputs(rendered):
    for th in ("midnight", "paper", "terminal", "blueprint"):
        for stem in (f"card-{th}", f"graph-{th}", f"card-{th}-portrait"):
            assert (rendered / f"{stem}.svg").exists()
            png = (rendered / f"{stem}.png").read_bytes()
            assert png[:8] == b"\x89PNG\r\n\x1a\n"
    # PNG sizes: card 2400x1260, poster 2400x2400, portrait 2160x2700
    def size(p):
        b = p.read_bytes()
        return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    assert size(rendered / "card-midnight.png") == (2400, 1260)
    assert size(rendered / "graph-midnight.png") == (2400, 2400)
    assert size(rendered / "card-midnight-portrait.png") == (2160, 2700)


def test_svg_accessible_and_self_contained(rendered):
    svg = (rendered / "card-paper.svg").read_text()
    assert re.search(r"<title id=\"t\">Ada Fixture: The Yak-Shaving Polyglot</title>", svg)
    assert "<desc" in svg and "Top skills: Python" in svg
    assert "http://" not in svg.replace("http://www.w3.org/2000/svg", "")
    assert "https://" not in svg


def test_private_repo_hidden(mgo, onto_dir, rendered):
    for p in rendered.glob("*.svg"):
        assert "secret-sauce" not in p.read_text(), p.name
    mgo.main(["render", "--out", str(onto_dir), "--theme", "midnight", "--no-avatar", "--no-png",
              "--show-private"])
    assert "secret-sauce" in (onto_dir / "out" / "graph-midnight.svg").read_text()


def test_tones(mgo, onto_dir, rendered):
    mgo.main(["render", "--out", str(onto_dir), "--theme", "paper", "--tone", "professional",
              "--no-avatar", "--no-png"])
    assert "Backend and ML Engineer" in (onto_dir / "out" / "card-paper.svg").read_text()


def test_avatar_embedded(mgo, onto_dir, tmp_path):
    png = (Path(mgo.__file__).parent.parent / "themes")  # any file works for the embed path
    img = tmp_path / "a.png"
    img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 32)
    mgo.main(["graph", "--out", str(onto_dir)])
    mgo.main(["render", "--out", str(onto_dir), "--theme", "paper", "--avatar", str(img), "--no-png"])
    assert 'href="data:image/png;base64,' in (onto_dir / "out" / "card-paper.svg").read_text()


@pytest.mark.parametrize("stem", ["card-midnight", "graph-midnight", "card-paper-portrait"])
def test_golden(rendered, stem):
    got = (rendered / f"{stem}.svg").read_text()
    path = GOLDEN / f"{stem}.svg"
    if os.environ.get("UPDATE_GOLDEN") or not path.exists():
        path.write_text(got)
        pytest.skip(f"golden written: {path.name}")
    assert got == path.read_text(), f"{stem}.svg differs from golden; rerun with UPDATE_GOLDEN=1 if intended"


def test_card_has_no_decoration_tells(rendered):
    svg = (rendered / "card-midnight.svg").read_text()
    assert "★" not in svg                       # no emoji-style badge stars
    assert "letter-spacing=\"2" not in svg      # no tracked uppercase eyebrows
    assert "rx=\"17\"" not in svg               # no skill pills


def test_long_texts_do_not_overlap_footer(mgo, onto_dir):
    p = onto_dir / "profile.md"
    p.write_text(p.read_text().replace("The Yak-Shaving Polyglot", "The Extremely Long Winded Yak-Shaving Polyglot Of Many Repos")
                 .replace("Six languages, one Dockerfile to rule them all.", "A very long tagline " * 8))
    mgo.main(["graph", "--out", str(onto_dir)])
    mgo.main(["render", "--out", str(onto_dir), "--theme", "paper", "--no-avatar", "--no-png"])
    svg = (onto_dir / "out" / "card-paper.svg").read_text()
    import re as _re
    ys = [float(y) for x, y in _re.findall(r'<text x="([\d.]+)" y="([\d.]+)"', svg) if float(x) < 690]
    footer = max(ys)
    assert footer == 594 and sorted(ys)[-3] <= 570   # everything but the footer sits above it


def test_large_account_renders_whole_graph_without_overlap(mgo, onto_dir):
    # 30 synthetic repos push the account past the skill-map threshold.
    stacks = [["python", "pandas", "jupyter", "data-visualization"],
              ["javascript", "react", "css", "front-end-development"],
              ["java", "minecraft", "game-modding", "gradle"]]
    for i in range(30):
        st = stacks[i % 3]
        body = f"[[bulk-{i}]] uses " + ", ".join(f"[[{x}]]" for x in st) + "."
        mgo.write_md(onto_dir / "repos" / f"bulk-{i}.md",
                     {"type": "repo", "name": f"bulk-{i}", "visibility": "public", "stars": 0}, body)
    mgo.main(["graph", "--out", str(onto_dir)])
    mgo.main(["render", "--out", str(onto_dir), "--theme", "paper", "--no-avatar", "--no-png"])
    poster = (onto_dir / "out" / "graph-paper.svg").read_text()
    assert "Game modding (" in poster            # clusters named in the legend
    import re as _re
    circles = [tuple(map(float, m)) for m in _re.findall(
        r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', poster.split('class="nodes"')[1].split("</g>")[0])]
    gj = json.loads((onto_dir / "graph.json").read_text())
    assert len(circles) == len(gj["nodes"])     # every repo and every skill is drawn
    for n in gj["nodes"]:                        # ... and named
        if n.get("visibility") != "private":
            assert f">{n['label']}</text>" in poster, n["label"]
    for i, (x1, y1, r1) in enumerate(circles):
        for x2, y2, r2 in circles[i + 1:]:
            assert ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5 >= r1 + r2 - 0.2
    card = (onto_dir / "out" / "card-paper.svg").read_text()
    assert ">Data visualization<" in card or ">Game modding<" in card
