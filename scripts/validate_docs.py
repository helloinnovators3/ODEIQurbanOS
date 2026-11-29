#!/usr/bin/env python3
"""Dependency-free structural checks for the ODEIQurbanOS documentation baseline."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "ROADMAP.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "docs/PRODUCT_REQUIREMENTS.md",
    "docs/MODULE_REGISTER.md",
    "docs/DEMO_DATA_REQUIREMENTS.md",
    "docs/decisions/0001-requirements-before-stack.md",
]


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    sys.exit(1)


for relative in REQUIRED:
    path = ROOT / relative
    if not path.is_file() or not path.read_text(encoding="utf-8").strip():
        fail(f"required document missing or empty: {relative}")

# Project-specific governance documents must not inherit another project's policy.
for relative in ("README.md", "CONTRIBUTING.md"):
    content = (ROOT / relative).read_text(encoding="utf-8")
    if "ULMS" in content:
        fail(f"cross-project governance reference found in {relative}")
if "ODEIQurbanOS" not in (ROOT / "README.md").read_text(encoding="utf-8"):
    fail("README does not identify this repository's project")

# Validate relative Markdown links in the root README and roadmap.
link_pattern = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
for relative in ("README.md", "ROADMAP.md"):
    source = ROOT / relative
    for target in link_pattern.findall(source.read_text(encoding="utf-8")):
        target = target.strip().split("#", 1)[0]
        if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue
        candidate = (source.parent / target).resolve()
        if ROOT.resolve() not in candidate.parents and candidate != ROOT.resolve():
            fail(f"link escapes repository in {relative}: {target}")
        if not candidate.exists():
            fail(f"broken local link in {relative}: {target}")

print(
    f"PASS: {len(REQUIRED)} required documents exist, root-document links resolve, "
    "and project governance is repository-specific."
)
