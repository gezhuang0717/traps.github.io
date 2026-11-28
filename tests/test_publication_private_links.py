"""Keep personal file access links out of public sources and final artifacts."""
import importlib.util
from pathlib import Path
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("private_link_gate", ROOT / "tools/publish.py")
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)


@pytest.mark.parametrize("url", [
    "https://github.com/gezhuang0717",
    "https://github.com/gezhuang0717/fixture",
    "https://raw.githubusercontent.com/gezhuang0717/fixture/main/notes.txt",
    "https://api.github.com/repos/gezhuang0717/fixture/contents/notes.txt",
    "https://drive.google.com/file/d/fixture/view",
    "https://drive.google.com/drive/u/0/folders/fixture",
    "https://drive.google.com/open?id=fixture",
    "https://docs.google.com/document/d/fixture/edit",
    "https://docs.google.com/spreadsheets/u/1/d/fixture/edit",
    "https://chatgpt.com/share/fixture",
    "https://chatgpt.com/c/fixture",
    "https://chatgpt.com/g/fixture/c/fixture",
    "https://chatgpt.com/library?file_id=fixture",
])
def test_personal_access_links_are_rejected_without_echoing_identifiers(url):
    hits = []
    P.scan_text(Path("page.html"), f'<a href="{url}">Read</a>', "page.html", hits)
    assert hits
    assert all("fixture" not in item for item in hits)


@pytest.mark.parametrize("escaped", [
    r'{"url":"https:\/\/drive.google.com\/file\/d\/fixture\/view"}',
    '<a href="https://drive.google.com&#47;file&#47;d&#47;fixture">Read</a>',
])
def test_normal_json_and_html_url_escaping_preserves_detection(escaped):
    hits = []
    P.scan_text(Path("data.json"), escaped, "data.json", hits)
    assert hits


def test_public_homepage_and_scholarly_references_remain_allowed():
    text = "\n".join([
        "https://gezhuang0717.github.io",
        "https://gezhuang0717.github.io/traps.github.io/",
        "https://github.com/jpanther/congo",
        "https://github.com/gezhuang0717-fixture/physics",
        "https://raw.githubusercontent.com/example/physics/main/table.csv",
        "https://amdc.impcas.ac.cn/masstables/Ame2026/filel.html",
        "https://doi.org/10.1088/1674-1137/abddaf",
        "https://www-nds.iaea.org/relnsd/vcharthtml/VChartHTML.html",
    ])
    hits = []
    P.scan_text(Path("references.html"), text, "references.html", hits)
    assert hits == []


@pytest.mark.parametrize("relative", [
    "content/en/lab.md", "data/links.yaml", "static/data/source.json",
    "layouts/_partials/link.html", "assets/css/extra.scss", "assets/img/title.svg",
    "i18n/en.yaml", "sites/congo/_default/params.toml", "react/src/Links.tsx",
])
def test_source_gate_scans_every_first_party_public_input(tmp_path, monkeypatch, relative):
    target = tmp_path / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("https://drive.google.com/file/d/fixture/view")
    monkeypatch.setattr(P, "ROOT", tmp_path)
    gate = P.Gate()
    P.check_privacy_sources(gate)
    assert not gate.ok
    assert any(relative in item for result in gate.results for item in result["items"])


def test_final_inspection_rejects_a_link_in_the_later_react_bundle(tmp_path, monkeypatch):
    public = tmp_path / "public"
    bundle = public / "react/assets/index.js"
    bundle.parent.mkdir(parents=True)
    bundle.write_text('const url="https://chatgpt.com/library?file_id=fixture";')
    monkeypatch.setattr(P, "PUBLIC", public)
    monkeypatch.setattr(sys, "argv", ["publish.py", "inspect"])
    with pytest.raises(SystemExit) as exc:
        P.main()
    assert exc.value.code == 1
    bundle.write_text('const url="https://gezhuang0717.github.io";')
    with pytest.raises(SystemExit) as exc:
        P.main()
    assert exc.value.code == 0


@pytest.mark.parametrize("exists", [False, True])
def test_final_inspection_cannot_pass_without_a_built_site(tmp_path, monkeypatch, exists):
    public = tmp_path / "public"
    if exists:
        public.mkdir()
    monkeypatch.setattr(P, "PUBLIC", public)
    monkeypatch.setattr(sys, "argv", ["publish.py", "inspect"])
    with pytest.raises(SystemExit) as exc:
        P.main()
    assert exc.value.code == 1


def test_ci_inspects_the_final_combined_artifact_before_uploading():
    workflow = yaml.safe_load((ROOT / ".github/workflows/hugo.yml").read_text())
    steps = workflow["jobs"]["validate"]["steps"]
    assemble = next(i for i, step in enumerate(steps) if "cp -R builds/react public/react" in step.get("run", ""))
    inspect = next(i for i, step in enumerate(steps) if "python tools/publish.py inspect" in step.get("run", ""))
    upload = next(i for i, step in enumerate(steps) if step.get("uses", "").startswith("actions/upload-artifact@"))
    assert assemble < inspect < upload
