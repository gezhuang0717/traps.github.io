"""Keep the public root README concise and separate from private science manuals.

The public site has its own editable content and documentation in normal source
files; private engineering notes, backup manifests and detailed methods belong
outside this public repository. This test validates README content at CI time
without accessing private repositories or contacting a network service.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"


def test_public_readme_restored_to_compact_academic_template():
    text = README.read_text(encoding="utf-8")
    assert text.startswith("# traps.github.io\n")
    assert "One set of content, three interchangeable themes." in text
    assert "Public source repository: <https://gezhuang0717.github.io>" in text
    assert "Live website: <https://gezhuang0717.github.io>" in text
    assert "https://github.com/gezhuang0717/traps.github.io" not in text
    assert "https://gezhuang0717.github.io/traps.github.io/" not in text
    assert "Validated changes to `main` automatically publish to GitHub Pages" in text
    for heading in ("## Structure", "## Local preview", "## Publication", "## Common edits"):
        assert heading in text
    assert 1000 <= len(text) < 3000, "Public README must remain a short introduction"


def test_detailed_private_science_content_not_in_root_readme():
    text = README.read_text(encoding="utf-8")
    # Do not prevent the public site from hosting reviewed scientific learning
    # pages; only stop the root README becoming a private research manual again.
    patterns = [
        r"(?i)website_manuals",
        r"(?i)\bprivate\b|\bbackups?\b|\bmanuals?\b",
        r"(?i)drive\.google\.com|chatgpt\.com/(?:share|c)/",
        r"(?i)/(?:Volumes|workspace|home)/",
        r"(?i)backups/traps",
        r"(?i)private[_/-]data",
        r"(?i)RFQ\s+(?:cooler|mass.?filter|workbench|ion.?guide)",
        r"(?i)(?:native\s+)?SIMION",
        r"(?i)EPICS|MCS6|TDC",
        r"(?i)electron.?gun|UCx|photofission",
        r"(?i)calibration\s+(?:subtabs|covariance|workflow)",
        r"(?i)\b(?:secret|password|token|api[_-]?key)\s*[:=]",
        r"-----BEGIN (?:OPENSSH|RSA|PRIVATE) KEY-----",
    ]
    for pattern in patterns:
        assert not re.search(pattern, text), f"Unexpected private-style README content: {pattern}"
