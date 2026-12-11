#!/usr/bin/env python3
"""Dependency-free structural checks for the ODEIQurbanOS documentation baseline."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "ROADMAP.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "docs/PRODUCT_REQUIREMENTS.md",
    "docs/MODULE_REGISTER.md",
    "docs/MODULE_ACCEPTANCE_CRITERIA.md",
    "docs/DEMO_DATA_REQUIREMENTS.md",
    "docs/decisions/0001-requirements-before-stack.md",
    ".github/pull_request_template.md",
    ".github/workflows/repository-docs.yml",
    ".github/dependabot.yml",
    "scripts/validate_docs.py",
    "tests/test_validate_docs.py",
]
LINK_PATTERN = re.compile(r"!?(?:\[[^\]]*\])\((<[^>]+>|[^)]+)\)")
REFERENCE_DEFINITION_PATTERN = re.compile(
    r"(?m)^[ \t]{0,3}\[[^\]]+\]:[ \t]*(?:<([^>\n]+)>|(\S+))"
)
ACCOUNTING_LABELS = {
    "total": ("Total modules", "Total target modules"),
    "built": ("Built", "Built"),
    "in_progress": ("In progress", "In progress"),
    "remaining": ("Remaining", "Remaining"),
    "blocked": ("Blocked", "Blocked"),
}


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def local_target(source: Path, raw_target: str, root: Path = ROOT):
    """Return a resolved in-repository target, or None for external/anchor-only links."""
    target = raw_target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    candidate = (source.parent / unquote(parsed.path)).resolve()
    root = root.resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError(f"link escapes repository: {raw_target}")
    return candidate


def _path_stays_within_root(path: Path, root: Path) -> bool:
    """Check the resolved path remains inside the repository root."""
    resolved = path.resolve()
    return resolved == root or root in resolved.parents


def validate_required_files(root: Path = ROOT) -> None:
    root = root.resolve()
    for relative in REQUIRED:
        path = root / relative
        if path.is_symlink() or not _path_stays_within_root(path, root):
            raise ValueError(f"required document symlink escapes or is not allowed: {relative}")
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            raise ValueError(f"required document missing or empty: {relative}")


def validate_project_identity(root: Path = ROOT) -> None:
    root = root.resolve()
    for relative in ("README.md", "CONTRIBUTING.md"):
        path = root / relative
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"project identity document missing or symlinked: {relative}")
        content = path.read_text(encoding="utf-8")
        if "ULMS" in content:
            raise ValueError(f"cross-project governance reference found in {relative}")
    if "ODEIQurbanOS" not in (root / "README.md").read_text(encoding="utf-8"):
        raise ValueError("README does not identify this repository's project")


def validate_canonical_project_identity(root: Path = ROOT) -> None:
    """Reject the retired product name in project-facing text, preserving source filenames."""
    extensions = {".md", ".yml", ".yaml", ".toml", ".json", ".txt", ".html", ".htm", ".css", ".js", ".mjs", ".cjs", ".svg", ".xml", ".ts", ".tsx", ".jsx", ".vue", ".svelte", ".sql", ".sh", ".ps1", ".ini", ".cfg", ".properties", ".tf", ".hcl", ".py", ".pyi", ".java", ".kt", ".kts", ".go", ".rs", ".rb", ".php", ".cs", ".c", ".h", ".cc", ".cpp", ".hpp", ".swift", ".dart", ".scala", ".groovy", ".gradle", ".ex", ".exs", ".erl", ".hrl", ".clj", ".cljs", ".lua", ".pl", ".pm", ".r", ".m", ".mm", ".astro", ".dockerfile"}
    legacy_name = re.compile(r"\bODEI[\s_-]+Quant\b", flags=re.IGNORECASE)
    source_filenames = (
        "ODEI_Quant_Complete_Platform_Blueprint.docx",
        "ODEI_Quant_Complete_Platform_Blueprint_v2.0.docx",
    )
    for source in sorted(root.rglob("*")):
        if source.is_symlink() or not source.is_file():
            continue
        if source.suffix.lower() not in extensions and source.name.lower() not in {"dockerfile", "containerfile", "makefile"}:
            continue
        if ".git" in source.parts:
            continue
        content = source.read_text(encoding="utf-8")
        for filename in source_filenames:
            content = content.replace(filename, "")
        if legacy_name.search(content):
            relative = source.relative_to(root)
            raise ValueError(
                f"non-canonical project identity found in {relative}; "
                "use ODEIQurbanOS (original source filenames are exempt)"
            )


def without_code_examples(content: str) -> str:
    """Remove fenced and inline code so example syntax is not treated as live Markdown."""
    visible = []
    fence_char = None
    fence_length = 0
    for line in content.splitlines():
        if fence_char is not None:
            closing = re.match(r"^ {0,3}(" + re.escape(fence_char) + r"+)[ \t]*$", line)
            if closing and len(closing.group(1)) >= fence_length:
                fence_char = None
                fence_length = 0
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if opening:
            fence = opening.group(1)
            fence_char = fence[0]
            fence_length = len(fence)
            continue
        # Inline code spans may contain Markdown-looking examples; leave unmatched
        # backticks untouched rather than deleting the rest of the line.
        line = re.sub(r"(`+)(.+?)\1", "", line)
        visible.append(line)
    return "\n".join(visible)


def validate_markdown_links(root: Path = ROOT) -> int:
    checked = 0
    for source in sorted(root.rglob("*.md")):
        if source.is_symlink() or not source.is_file() or ".git" in source.parts:
            continue
        content = without_code_examples(source.read_text(encoding="utf-8"))
        raw_targets = LINK_PATTERN.findall(content)
        raw_targets.extend(
            first or second
            for first, second in REFERENCE_DEFINITION_PATTERN.findall(content)
        )
        for raw_target in raw_targets:
            target = local_target(source, raw_target, root)
            if target is None:
                continue
            checked += 1
            if not target.exists():
                relative = source.relative_to(root)
                raise ValueError(f"broken local link in {relative}: {raw_target}")
    return checked


def _accounting_value(document: str, pattern: str, description: str) -> str:
    matches = list(re.finditer(pattern, document, flags=re.IGNORECASE | re.MULTILINE))
    if not matches:
        raise ValueError(f"module accounting entry missing: {description}")
    if len(matches) != 1:
        raise ValueError(f"module accounting entry must appear exactly once: {description}")
    value = re.match(
        r"\s*(Undetermined|\d+)(?=\s|$)",
        matches[0].group(1),
        flags=re.IGNORECASE,
    )
    if not value:
        raise ValueError(
            f"module accounting value must be a non-negative integer or Undetermined: {description}"
        )
    return value.group(1).lower()



def validate_no_escaped_markdown_linebreaks(root: Path = ROOT) -> None:
    """Reject literal backslash-n sequences that accidentally join Markdown lines."""
    for source in sorted(root.rglob("*.md")):
        if source.is_symlink() or not source.is_file() or ".git" in source.parts:
            continue
        content = source.read_text(encoding="utf-8")
        if "\\n|" in content:
            relative = source.relative_to(root)
            raise ValueError(f"literal escaped newline before Markdown table row in {relative}")


def validate_module_accounting(root: Path = ROOT) -> None:
    """Derive module status totals and keep roadmap/register summaries synchronized."""
    roadmap = (root / "ROADMAP.md").read_text(encoding="utf-8")
    if "## Module accounting" not in roadmap:
        raise ValueError("module accounting section missing: ROADMAP.md")
    roadmap = roadmap.split("## Module accounting", 1)[1]
    register = (root / "docs/MODULE_REGISTER.md").read_text(encoding="utf-8")
    readme = (root / "README.md").read_text(encoding="utf-8")
    for _, (roadmap_label, register_label) in ACCOUNTING_LABELS.items():
        roadmap_value = _accounting_value(
            roadmap,
            rf"^- \*\*{re.escape(roadmap_label)}:\*\*\s*(.+)$",
            f"ROADMAP.md {roadmap_label}",
        )
        register_value = _accounting_value(
            register,
            rf"^\|\s*{re.escape(register_label)}\s*\|\s*([^|]+)\|",
            f"docs/MODULE_REGISTER.md {register_label}",
        )
        if roadmap_value != register_value:
            raise ValueError(
                f"module accounting drift for {roadmap_label}: "
                f"ROADMAP.md says {roadmap_value}, MODULE_REGISTER.md says {register_value}"
            )

    rows = re.findall(
        r"(?m)^\|\s*(OQ-\d{2})\s*\|[^|\n]*\|[^|\n]*\|[^|\n]*"
        r"\|\s*(Not started|In progress|Built|Blocked|Deferred)\s*\|",
        register,
    )
    expected_ids = [f"OQ-{number:02d}" for number in range(1, 25)]
    if len(rows) != 24 or sorted(module_id for module_id, _ in rows) != expected_ids:
        raise ValueError(
            "module register must contain exactly one status row for each OQ-01 through OQ-24"
        )

    statuses = [status for _, status in rows]
    derived = {
        "total": 24,
        "built": statuses.count("Built"),
        "in_progress": statuses.count("In progress"),
        "remaining": 24 - statuses.count("Built"),
        "blocked": statuses.count("Blocked"),
    }
    readme_labels = {
        "total": "Target modules in supplied blueprint",
        "built": "Verified built",
        "in_progress": "In progress",
        "remaining": "Remaining",
    }
    for key, expected_value in derived.items():
        roadmap_label, register_label = ACCOUNTING_LABELS[key]
        for document, label in ((roadmap, roadmap_label), (register, register_label)):
            pattern = (
                rf"^- \*\*{re.escape(label)}:\*\*\s*(.+)$"
                if document is roadmap
                else rf"^\|\s*{re.escape(label)}\s*\|\s*([^|]+)\|"
            )
            actual = _accounting_value(document, pattern, label)
            if actual != str(expected_value):
                raise ValueError(
                    f"module status drift for {label}: summary says {actual}, "
                    f"24 module rows derive {expected_value}"
                )

        if key in readme_labels:
            label = readme_labels[key]
            actual = _accounting_value(
                readme,
                rf"^\|\s*{re.escape(label)}\s*\|\s*([^|]+)\|",
                f"README.md {label}",
            )
            if actual != str(expected_value):
                raise ValueError(
                    f"module accounting drift for {label}: README.md says {actual}, "
                    f"24 module rows derive {expected_value}"
                )




def validate_roadmap_workstream_status(root: Path = ROOT) -> None:
    """Prevent all-blocked module groups from being described as merely not started."""
    register = (root / "docs/MODULE_REGISTER.md").read_text(encoding="utf-8")
    roadmap = (root / "ROADMAP.md").read_text(encoding="utf-8")
    rows = re.findall(
        r"(?m)^\|\s*(OQ-\d{2})\s*\|[^|\n]*\|[^|\n]*\|[^|\n]*"
        r"\|\s*(Not started|In progress|Built|Blocked|Deferred)\s*\|",
        register,
    )
    statuses = {module_id: status for module_id, status in rows}
    workstreams = {
        "Market data, research, strategy, backtesting and paper trading": {
            f"OQ-{number:02d}" for number in range(5, 15)
        },
        "Risk, portfolio, ledger and compliance": {
            "OQ-04", "OQ-17", "OQ-18", "OQ-19"
        },
        "Marketplace, billing, developer and institutional capabilities": {
            "OQ-21", "OQ-22", "OQ-23", "OQ-24"
        },
    }
    for workstream, module_ids in workstreams.items():
        if not all(statuses.get(module_id) == "Blocked" for module_id in module_ids):
            continue
        matches = re.findall(
            rf"(?m)^\|\s*{re.escape(workstream)}\s*\|\s*"
            r"(Not started|In progress|Built|Blocked|Deferred)\s*\|",
            roadmap,
        )
        if len(matches) != 1:
            raise ValueError(
                f"roadmap workstream must appear exactly once for blocked modules: {workstream}"
            )
        if matches[0] != "Blocked":
            raise ValueError(
                f"roadmap workstream status drift for {workstream}: "
                "all corresponding modules are Blocked but the workstream is "
                + matches[0]
            )

def validate_module_acceptance_criteria(root: Path = ROOT) -> None:
    """Require complete draft acceptance rows for every baseline module ID."""
    content = (root / "docs/MODULE_ACCEPTANCE_CRITERIA.md").read_text(encoding="utf-8")
    rows = re.findall(
        r"(?m)^\|\s*(OQ-\d{2})\s*\|([^|\n]*)\|([^|\n]*)\|([^|\n]*)\|",
        content,
    )
    expected = [f"OQ-{number:02d}" for number in range(1, 25)]
    ids = [module_id for module_id, *_ in rows]
    if len(rows) != 24 or sorted(ids) != expected:
        raise ValueError(
            "module acceptance criteria must contain exactly one row for each OQ-01 through OQ-24"
        )
    for module_id, name, dependencies, criteria in rows:
        for field_name, value in (
            ("module name", name),
            ("draft prerequisite dependencies", dependencies),
            ("draft acceptance criteria", criteria),
        ):
            if not value.strip():
                raise ValueError(
                    f"module acceptance row {module_id} has an empty {field_name} field"
                )


def validate_demo_data_requirements(root: Path = ROOT) -> None:
    content = (root / "docs/DEMO_DATA_REQUIREMENTS.md").read_text(encoding="utf-8").lower()
    required_concepts = (
        "turn on",
        "turn off",
        "hide",
        "show",
        "seed",
        "reset",
        "remove",
        "production",
        "tenant",
        "audit",
        "authorization",
    )
    missing = [term for term in required_concepts if term not in content]
    if missing:
        raise ValueError("demo-data requirements missing concepts: " + ", ".join(missing))



def validate_workflow_security(root: Path = ROOT) -> None:
    """Keep the documentation workflow least-privileged and its action immutable."""
    workflow = (root / ".github/workflows/repository-docs.yml").read_text(encoding="utf-8")
    trigger_block = re.search(
        r"(?ms)^on:[ \t]*\n((?:(?: {2,}[^\n]*|)[ \t]*\n)*)",
        workflow,
    )
    if not trigger_block:
        raise ValueError("documentation workflow must declare explicit pull_request and main push triggers")
    forbidden_triggers = re.findall(
        r"(?m)^  (pull_request_target|workflow_run)\s*:",
        workflow,
    )
    if forbidden_triggers:
        raise ValueError(
            "documentation workflow must not use privileged or artifact-triggered events: "
            + ", ".join(sorted(set(forbidden_triggers)))
        )
    trigger_names = re.findall(r"(?m)^  ([A-Za-z_][A-Za-z0-9_-]*):", trigger_block.group(1))
    if trigger_names != ["pull_request", "push"]:
        raise ValueError(
            "documentation workflow triggers must be limited to pull_request and push on main"
        )
    if not re.search(
        r"(?m)^    branches:[ \t]*\[[ \t]*main[ \t]*\][ \t]*$",
        trigger_block.group(1),
    ):
        raise ValueError("documentation workflow push trigger must be limited to main")
    permission_blocks = re.findall(r"(?m)^permissions:", workflow)
    if len(permission_blocks) != 1:
        raise ValueError("documentation workflow must define exactly one permissions block")
    if re.search(r"(?m)^ {2,}permissions:", workflow):
        raise ValueError("job-level permissions overrides are not allowed in the documentation workflow")
    permissions = re.search(
        r"(?m)^permissions:\s*\n((?:^  [^ \t\n].*\n?)*)",
        workflow,
    )
    permission_entries = (
        [line.strip() for line in permissions.group(1).splitlines() if line.strip()]
        if permissions
        else []
    )
    if permission_entries != ["contents: read"]:
        raise ValueError("documentation workflow permissions must be limited to contents: read")
    steps_section = workflow.split("steps:", 1)[-1]
    step_blocks = re.split(r"(?m)(?=^ {6}- )", steps_section)
    checkout_blocks = [
        block
        for block in step_blocks
        if re.search(r"(?m)^(?: {6}-\s+uses:| {8}uses:)\s*actions/checkout@", block)
    ]
    checkout_refs = [
        match.group(1)
        for block in checkout_blocks
        if (match := re.search(
            r"(?m)^(?: {6}-\s+uses:| {8}uses:)\s*actions/checkout@([^\s#]+)(?:\s+#.*)?$",
            block,
        ))
    ]
    if (
        not checkout_refs
        or len(checkout_refs) != len(checkout_blocks)
        or any(not re.fullmatch(r"[0-9a-f]{40}", reference) for reference in checkout_refs)
    ):
        raise ValueError("every actions/checkout use must be pinned to a full commit SHA")

    # Pin every remote action, not only checkout: another action can execute
    # arbitrary code with the job's token and runner permissions.
    action_uses = re.findall(
        r"(?m)^\s*(?:-\s*)?uses:\s*([^\s#]+)",
        workflow,
    )
    for action in action_uses:
        if action.startswith("./"):
            continue
        reference = action.rsplit("@", 1)[-1] if "@" in action else ""
        if not re.fullmatch(r"[0-9a-f]{40}", reference):
            raise ValueError(
                f"every remote GitHub Action must be pinned to a full commit SHA: {action}"
            )
    for block in checkout_blocks:
        # GitHub only consumes action inputs beneath that step's own `with:`
        # mapping. A similarly indented key under `env:` or another field
        # must never satisfy this supply-chain control.
        lines = block.splitlines()
        with_headers = [
            index
            for index, line in enumerate(lines)
            if re.fullmatch(r" {8}with:[ \t]*(?:#.*)?", line)
        ]
        if len(with_headers) != 1:
            raise ValueError("every actions/checkout use must set persist-credentials: false")
        with_lines = []
        for line in lines[with_headers[0] + 1:]:
            stripped = line.lstrip(" ")
            indentation = len(line) - len(stripped)
            if stripped and not stripped.startswith("#") and indentation <= 8:
                break
            with_lines.append(line)
        credential_settings = re.findall(
            r"(?m)^ {10}persist-credentials:[ \t]*(\S+)(?:[ \t]+#.*)?$",
            "\n".join(with_lines),
        )
        if credential_settings != ["false"]:
            raise ValueError("every actions/checkout use must set persist-credentials: false")

    dependabot = (root / ".github/dependabot.yml").read_text(encoding="utf-8")
    if not re.search(r"(?m)^version:\s*2\s*$", dependabot):
        raise ValueError("Dependabot configuration must use version 2")
    if "package-ecosystem: github-actions" not in dependabot:
        raise ValueError("Dependabot must monitor GitHub Actions")
    if not re.search(r"(?m)^\s+interval:\s*weekly\s*$", dependabot):
        raise ValueError("GitHub Actions dependency updates must run weekly")




def validate_built_module_evidence(root: Path = ROOT) -> None:
    """Require a merged-source commit and CI-run URL for Built-module traceability.

    This structural check does not query GitHub to verify the run conclusion; the
    referenced run must be reviewed as successful before the module is marked Built.
    """
    register = (root / "docs/MODULE_REGISTER.md").read_text(encoding="utf-8")
    rows = re.findall(
        r"(?m)^\|\s*(OQ-\d{2})\s*\|[^|\n]*\|[^|\n]*\|[^|\n]*"
        r"\|\s*Built\s*\|([^|\n]*)\|",
        register,
    )
    for module_id, evidence in rows:
        if not re.search(r"\b[0-9a-f]{40}\b", evidence, flags=re.IGNORECASE):
            raise ValueError(
                f"Built module lacks a full merged commit SHA in its evidence: {module_id}"
            )
        if not re.search(
            r"https://github\.com/[^ )]+/actions/runs/\d+",
            evidence,
            flags=re.IGNORECASE,
        ):
            raise ValueError(
                f"Built module lacks a GitHub Actions run URL for evidence traceability: {module_id}"
            )

def validate_acceptance_dependencies(root: Path = ROOT) -> None:
    """Require every proposed module prerequisite to reference a known, different module."""
    content = (root / "docs/MODULE_ACCEPTANCE_CRITERIA.md").read_text(encoding="utf-8")
    rows = re.findall(
        r"(?m)^\|\s*(OQ-\d{2})\s*\|([^|\n]*)\|([^|\n]*)\|([^|\n]*)\|",
        content,
    )
    expected = {f"OQ-{number:02d}" for number in range(1, 25)}
    if len(rows) != 24 or {module_id for module_id, *_ in rows} != expected:
        raise ValueError("module prerequisite matrix must contain exactly one row for each OQ-01 through OQ-24")
    for module_id, _name, dependencies, _criteria in rows:
        references = re.findall(r"\bOQ-\d{2}\b", dependencies)
        unknown = sorted(set(references) - expected)
        if unknown:
            raise ValueError(
                f"unknown module prerequisite for {module_id}: " + ", ".join(unknown)
            )
        if module_id in references:
            raise ValueError(f"module cannot depend on itself: {module_id}")

    graph = {
        module_id: set(re.findall(r"\bOQ-\d{2}\b", dependencies))
        for module_id, _name, dependencies, _criteria in rows
    }
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(module_id: str, trail: list[str]) -> None:
        if module_id in visiting:
            cycle_start = trail.index(module_id)
            cycle = trail[cycle_start:] + [module_id]
            raise ValueError("circular module prerequisites: " + " -> ".join(cycle))
        if module_id in visited:
            return
        visiting.add(module_id)
        for dependency in sorted(graph[module_id]):
            visit(dependency, trail + [module_id])
        visiting.remove(module_id)
        visited.add(module_id)

    for module_id in sorted(expected):
        visit(module_id, [])


def main() -> int:
    try:
        validate_required_files()
        validate_project_identity()
        validate_canonical_project_identity()
        links = validate_markdown_links()
        validate_no_escaped_markdown_linebreaks()
        validate_module_acceptance_criteria()
        validate_acceptance_dependencies()
        validate_demo_data_requirements()
        validate_module_accounting()
        validate_roadmap_workstream_status()
        validate_built_module_evidence()
        validate_workflow_security()
    except (OSError, UnicodeError, ValueError) as error:
        fail(str(error))
    print(
        f"PASS: {len(REQUIRED)} required files exist; {links} local Markdown links resolve; "
        "canonical project identity, Markdown line integrity, synchronized module accounting, roadmap/workstream blocker alignment, built-module evidence traceability, 24-module acceptance coverage, MAC demo-data safety, and workflow supply-chain controls are present."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
