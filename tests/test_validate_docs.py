"""Unit tests for the repository documentation validator."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "validate_docs.py"
SPEC = importlib.util.spec_from_file_location("validate_docs", MODULE_PATH)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


def legacy_product_name(separator=' '):
    return 'ODEI' + separator + 'Quant'


class LocalTargetTests(unittest.TestCase):
    def test_external_and_anchor_links_are_skipped(self):
        source = Path("/repo/docs/page.md")
        self.assertIsNone(validator.local_target(source, "https://example.com"))
        self.assertIsNone(validator.local_target(source, "#section"))

    def test_relative_path_and_query_resolve(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            target = root / "README.md"
            target.write_text("ok", encoding="utf-8")
            resolved = validator.local_target(docs / "page.md", "../README.md?view=1", root)
            self.assertEqual(resolved, target.resolve())

    def test_encoded_path_resolves(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            target = docs / "my file.md"
            target.write_text("ok", encoding="utf-8")
            resolved = validator.local_target(docs / "page.md", "my%20file.md", root)
            self.assertEqual(resolved, target.resolve())

    def test_repository_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            with self.assertRaisesRegex(ValueError, "escapes repository"):
                validator.local_target(root / "README.md", "../../outside.md", root)


class RepositoryValidationTests(unittest.TestCase):
    def make_required_tree(self, root):
        for relative in validator.REQUIRED:
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("baseline", encoding="utf-8")

    def test_required_files_accept_complete_nonempty_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_required_tree(root)
            validator.validate_required_files(root)

    def test_required_files_reject_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_required_tree(root)
            (root / validator.REQUIRED[0]).unlink()
            with self.assertRaisesRegex(ValueError, "required document missing or empty"):
                validator.validate_required_files(root)

    def test_required_files_reject_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_required_tree(root)
            (root / validator.REQUIRED[0]).write_text("  ", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "required document missing or empty"):
                validator.validate_required_files(root)

    def test_required_files_reject_symlinked_required_document(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            self.make_required_tree(root)
            external = Path(outside) / "README.md"
            external.write_text("external content", encoding="utf-8")
            (root / "README.md").unlink()
            (root / "README.md").symlink_to(external)
            with self.assertRaisesRegex(ValueError, "symlinked"):
                validator.validate_required_files(root)

    def test_required_files_reject_parent_directory_symlink_escape(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            self.make_required_tree(root)
            external_docs = Path(outside) / "docs"
            (root / "docs").rename(external_docs)
            (root / "docs").symlink_to(external_docs, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink escapes"):
                validator.validate_required_files(root)

    def test_required_files_include_validator_and_test_suite(self):
        self.assertIn("scripts/validate_docs.py", validator.REQUIRED)
        self.assertIn("tests/test_validate_docs.py", validator.REQUIRED)


    def test_project_identity_rejects_cross_project_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# ODEIQurbanOS", encoding="utf-8")
            (root / "CONTRIBUTING.md").write_text("ULMS workflow", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "cross-project governance"):
                validator.validate_project_identity(root)

    def test_project_identity_requires_project_name(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# Another project", encoding="utf-8")
            (root / "CONTRIBUTING.md").write_text("Project workflow", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not identify"):
                validator.validate_project_identity(root)

    def test_project_identity_rejects_symlinked_identity_document(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            (root / "CONTRIBUTING.md").write_text("Project workflow", encoding="utf-8")
            external = Path(outside) / "README.md"
            external.write_text("# ODEIQurbanOS", encoding="utf-8")
            (root / "README.md").symlink_to(external)
            with self.assertRaisesRegex(ValueError, "symlinked"):
                validator.validate_project_identity(root)

    def test_canonical_identity_rejects_legacy_name_in_any_project_document(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# ODEIQurbanOS", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs" / "guide.md").write_text(
                f'This still refers to {legacy_product_name()}.', encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "non-canonical project identity"):
                validator.validate_canonical_project_identity(root)

    def test_canonical_identity_allows_original_source_filenames(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "README.md").write_text(
                "`ODEI_Quant_Complete_Platform_Blueprint.docx` and "
                "`ODEI_Quant_Complete_Platform_Blueprint_v2.0.docx`",
                encoding="utf-8",
            )
            validator.validate_canonical_project_identity(root)


    def test_canonical_identity_scans_all_supported_project_text_formats(self):
        for extension in (".md", ".yml", ".yaml", ".toml", ".json", ".txt", ".html", ".htm", ".css", ".js", ".mjs", ".cjs", ".svg", ".xml", ".ts", ".tsx", ".jsx", ".vue", ".svelte", ".sql", ".sh", ".ps1", ".ini", ".cfg", ".properties", ".tf", ".hcl", ".py", ".pyi", ".java", ".kt", ".kts", ".go", ".rs", ".rb", ".php", ".cs", ".c", ".h", ".cc", ".cpp", ".hpp", ".swift", ".dart", ".scala", ".groovy", ".gradle", ".ex", ".exs", ".erl", ".hrl", ".clj", ".cljs", ".lua", ".pl", ".pm", ".r", ".m", ".mm", ".astro", ".dockerfile"):
            with self.subTest(extension=extension), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                docs = root / "docs"
                docs.mkdir()
                (docs / ("config" + extension)).write_text(
                    f'project label: {legacy_product_name("-")}', encoding="utf-8"
                )
                with self.assertRaisesRegex(ValueError, "non-canonical project identity"):
                    validator.validate_canonical_project_identity(root)

    def test_canonical_identity_scans_frontend_source_formats(self):
        for extension in (".html", ".css", ".js", ".mjs", ".cjs", ".svg", ".xml"):
            with self.subTest(extension=extension), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source = root / ("frontend" + extension)
                source.write_text(f'const productName = \'{legacy_product_name()}\';', encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "non-canonical project identity"):
                    validator.validate_canonical_project_identity(root)

    def test_canonical_identity_scans_additional_application_source_formats(self):
        for extension in (".ts", ".tsx", ".jsx", ".vue", ".svelte", ".sql", ".sh", ".ps1", ".ini", ".cfg", ".properties", ".tf", ".hcl"):
            with self.subTest(extension=extension), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source = root / ("application" + extension)
                source.write_text(f'product_label = \'{legacy_product_name()}\';', encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "non-canonical project identity"):
                    validator.validate_canonical_project_identity(root)

    def test_canonical_identity_scans_extensionless_build_files(self):
        for filename in ("Dockerfile", "Containerfile", "Makefile"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / filename).write_text(
                    f"LABEL product={legacy_product_name()}", encoding="utf-8"
                )
                with self.assertRaisesRegex(ValueError, "non-canonical project identity"):
                    validator.validate_canonical_project_identity(root)

    def test_canonical_identity_skips_symlinks_to_external_files(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            external = Path(outside) / "outside.py"
            external.write_text(legacy_product_name(), encoding="utf-8")
            (root / "linked.py").symlink_to(external)
            validator.validate_canonical_project_identity(root)

    def test_canonical_identity_matching_is_case_insensitive_and_accepts_separators(self):
        for legacy_name in (legacy_product_name().lower(), legacy_product_name("_"), legacy_product_name("-")):
            with self.subTest(legacy_name=legacy_name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "guide.md").write_text(legacy_name, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "non-canonical project identity"):
                    validator.validate_canonical_project_identity(root)

    def test_markdown_links_count_existing_local_targets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (root / "README.md").write_text("# Project", encoding="utf-8")
            (docs / "guide.md").write_text("[home](../README.md) [external](https://example.com)", encoding="utf-8")
            self.assertEqual(validator.validate_markdown_links(root), 1)

    def test_markdown_link_scanner_skips_symlinked_markdown_sources(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            external = Path(outside) / "external.md"
            external.write_text("[missing](./not-in-repository.md)", encoding="utf-8")
            (root / "linked.md").symlink_to(external)
            self.assertEqual(validator.validate_markdown_links(root), 0)

    def test_markdown_links_reject_missing_local_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("[missing](./absent.md)", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "broken local link"):
                validator.validate_markdown_links(root)

    def test_markdown_reference_definitions_reject_missing_local_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "See [architecture][arch].\n\n[arch]: docs/missing.md",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "broken local link"):
                validator.validate_markdown_links(root)

    def test_markdown_reference_definitions_count_existing_local_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "architecture.md").write_text("# Architecture", encoding="utf-8")
            (root / "README.md").write_text(
                "See [architecture][arch].\n\n[arch]: docs/architecture.md",
                encoding="utf-8",
            )
            self.assertEqual(validator.validate_markdown_links(root), 1)

    def test_markdown_links_ignore_fenced_and_inline_code_examples(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "Real link: [home](./present.md)\n\n"
                "```markdown\n[example](./missing-fenced.md)\n```\n\n"
                "Inline example: `[example](./missing-inline.md)`\n",
                encoding="utf-8",
            )
            (root / "present.md").write_text("exists", encoding="utf-8")
            self.assertEqual(validator.validate_markdown_links(root), 1)

    def test_markdown_links_support_tilde_fences(self):
        content = "~~~md\n[example](./not-a-real-link.md)\n~~~\n[real](./ok.md)"
        self.assertEqual(
            validator.without_code_examples(content).strip(),
            "[real](./ok.md)",
        )


    def test_markdown_validator_rejects_escaped_newline_before_table_row(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "ROADMAP.md").write_text("| first |\\n| second |", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "literal escaped newline"):
                validator.validate_no_escaped_markdown_linebreaks(root)



    def make_built_module_evidence_doc(self, root, evidence):
        docs = root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        register = (
            "| ID | Module | Scope | Dependencies | Status | Evidence |\n"
            "|---|---|---|---|---|---|\n"
            f"| OQ-01 | Module | Scope | Dependencies | Built | {evidence} |\n"
        )
        (docs / "MODULE_REGISTER.md").write_text(register, encoding="utf-8")

    def test_built_module_evidence_requires_commit_and_ci_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = (
                "Merged commit SHA 0123456789abcdef0123456789abcdef01234567; "
                "acceptance CI https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/12345"
            )
            self.make_built_module_evidence_doc(root, evidence)
            validator.validate_built_module_evidence(root)

    def test_built_module_evidence_rejects_missing_commit_sha(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = "acceptance CI https://github.com/helloinnovators3/ODEIQurbanOS/actions/runs/12345"
            self.make_built_module_evidence_doc(root, evidence)
            with self.assertRaisesRegex(ValueError, "full merged commit SHA"):
                validator.validate_built_module_evidence(root)

    def test_built_module_evidence_rejects_missing_ci_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = "Merged commit SHA 0123456789abcdef0123456789abcdef01234567"
            self.make_built_module_evidence_doc(root, evidence)
            with self.assertRaisesRegex(ValueError, "GitHub Actions run URL for evidence traceability"):
                validator.validate_built_module_evidence(root)

    def make_workstream_status_docs(self, root, workstream_status="Blocked", in_progress_module=None):
        docs = root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        register = (
            "| ID | Module | Scope | Dependencies | Status | Evidence |\n"
            "|---|---|---|---|---|---|\n"
        )
        for number in range(1, 25):
            status = "In progress" if number == in_progress_module else "Blocked"
            register += f"| OQ-{number:02d} | Module | Scope | Dependencies | {status} | Pending |\n"
        (docs / "MODULE_REGISTER.md").write_text(register, encoding="utf-8")
        rows = [
            ("Market data, research, strategy, backtesting and paper trading", workstream_status),
            ("Risk, portfolio, ledger and compliance", "Blocked"),
            ("Marketplace, billing, developer and institutional capabilities", "Blocked"),
        ]
        roadmap = "| Workstream | Status | Evidence |\n|---|---|---|\n"
        for name, status in rows:
            roadmap += f"| {name} | {status} | Pending |\n"
        (root / "ROADMAP.md").write_text(roadmap, encoding="utf-8")

    def test_roadmap_workstreams_require_blocked_when_all_modules_are_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workstream_status_docs(root)
            validator.validate_roadmap_workstream_status(root)

    def test_roadmap_workstreams_reject_not_started_when_all_modules_are_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workstream_status_docs(root, workstream_status="Not started")
            with self.assertRaisesRegex(ValueError, "all corresponding modules are Blocked"):
                validator.validate_roadmap_workstream_status(root)

    def test_roadmap_workstream_guard_allows_mixed_module_statuses_for_review(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workstream_status_docs(root, workstream_status="Not started", in_progress_module=5)
            validator.validate_roadmap_workstream_status(root)

    def make_module_acceptance_doc(self, root, content=None):
        docs = root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        if content is None:
            rows = "".join(
                f"| OQ-{number:02d} | Module | Draft prerequisites | Draft criteria |\n"
                for number in range(1, 25)
            )
            content = "# Draft module acceptance criteria\n\n" + rows
        (docs / "MODULE_ACCEPTANCE_CRITERIA.md").write_text(content, encoding="utf-8")

    def test_module_acceptance_criteria_accepts_all_24_unique_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_module_acceptance_doc(root)
            validator.validate_module_acceptance_criteria(root)

    def test_module_acceptance_criteria_rejects_missing_module(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rows = "".join(
                f"| OQ-{number:02d} | Module | Draft prerequisites | Draft criteria |\n"
                for number in range(1, 24)
            )
            self.make_module_acceptance_doc(root, rows)
            with self.assertRaisesRegex(ValueError, "exactly one row"):
                validator.validate_module_acceptance_criteria(root)

    def test_module_acceptance_criteria_rejects_duplicate_module(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rows = "".join(
                f"| OQ-{number:02d} | Module | Draft prerequisites | Draft criteria |\n"
                for number in range(1, 25)
            ) + "| OQ-01 | Duplicate | Duplicate prerequisites | Duplicate criteria |\n"
            self.make_module_acceptance_doc(root, rows)
            with self.assertRaisesRegex(ValueError, "exactly one row"):
                validator.validate_module_acceptance_criteria(root)

    def test_demo_data_requirements_reject_missing_safety_concept(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "DEMO_DATA_REQUIREMENTS.md").write_text(
                "turn on; turn off; hide; show; seed; reset; remove; production; tenant; audit",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "authorization"):
                validator.validate_demo_data_requirements(root)

    def test_demo_data_requirements_reject_missing_turn_on_control(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "DEMO_DATA_REQUIREMENTS.md").write_text(
                "turn off; hide; show; seed; reset; remove; production; tenant; audit; authorization",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "turn on"):
                validator.validate_demo_data_requirements(root)

    def test_demo_data_requirements_reject_missing_turn_off_control(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "DEMO_DATA_REQUIREMENTS.md").write_text(
                "turn on; hide; show; seed; reset; remove; production; tenant; audit; authorization",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "turn off"):
                validator.validate_demo_data_requirements(root)

    def test_demo_data_requirements_reject_missing_seed_control(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "DEMO_DATA_REQUIREMENTS.md").write_text(
                "enable / disable; hide / show; reset; remove; production; tenant; audit; authorization",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "seed"):
                validator.validate_demo_data_requirements(root)

    def test_demo_data_requirements_reject_missing_reset_control(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "DEMO_DATA_REQUIREMENTS.md").write_text(
                "enable / disable; hide / show; seed; remove; production; tenant; audit; authorization",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "reset"):
                validator.validate_demo_data_requirements(root)

    def make_accounting_docs(self, root, roadmap_built="0", register_built="0"):
        docs = root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        built = int(register_built)
        blocked = 24 - built
        (root / "ROADMAP.md").write_text(
            "## Module accounting\n"
            f"- **Total modules:** 24\n"
            f"- **Built:** {roadmap_built} verified\n"
            "- **In progress:** 0\n"
            f"- **Remaining:** {24 - built}\n"
            f"- **Blocked:** {24 - built}\n",
            encoding="utf-8",
        )
        register = (
            "| Total target modules | 24 | baseline |\n"
            f"| Built | {register_built} | verified |\n"
            "| In progress | 0 | none |\n"
            f"| Remaining | {24 - built} | requires approved total |\n"
            f"| Blocked | {blocked} | approval gates |\n\n"
            "| ID | Module | Scope | Dependencies | Status | Evidence |\n"
            "|---|---|---|---|---|---|\n"
        )
        for number in range(1, 25):
            status = "Built" if number <= built else "Blocked"
            register += f"| OQ-{number:02d} | Module | Scope | Dependency | {status} | Evidence |\n"
        (docs / "MODULE_REGISTER.md").write_text(register, encoding="utf-8")
        (root / "README.md").write_text(
            "| Metric | Count |\n|---|---:|\n"
            "| Target modules in supplied blueprint | 24 |\n"
            f"| Verified built | {built} |\n"
            "| In progress | 0 |\n"
            f"| Remaining | {24 - built} |\n",
            encoding="utf-8",
        )


    def test_module_accounting_accepts_matching_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_accounting_docs(root)
            validator.validate_module_accounting(root)

    def test_module_accounting_rejects_roadmap_register_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_accounting_docs(root, roadmap_built="1", register_built="0")
            with self.assertRaisesRegex(ValueError, "module accounting drift for Built"):
                validator.validate_module_accounting(root)

    def test_module_accounting_rejects_duplicate_roadmap_metric(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_accounting_docs(root)
            roadmap = root / "ROADMAP.md"
            roadmap.write_text(
                roadmap.read_text(encoding="utf-8") + "- **Built:** 0 duplicate\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "exactly once: ROADMAP.md Built"):
                validator.validate_module_accounting(root)

    def test_module_accounting_rejects_duplicate_register_metric(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_accounting_docs(root)
            register = root / "docs/MODULE_REGISTER.md"
            register.write_text(
                register.read_text(encoding="utf-8") + "| Built | 0 | duplicate |\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "exactly once: docs/MODULE_REGISTER.md Built"):
                validator.validate_module_accounting(root)

    def test_module_accounting_rejects_decimal_count(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_accounting_docs(root, roadmap_built="1.5", register_built="1")
            with self.assertRaisesRegex(ValueError, "non-negative integer"):
                validator.validate_module_accounting(root)

    def test_module_accounting_rejects_negative_count(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_accounting_docs(root, roadmap_built="-1", register_built="0")
            with self.assertRaisesRegex(ValueError, "non-negative integer"):
                validator.validate_module_accounting(root)


    def make_workflow_security_files(
        self,
        root,
        checkout_ref="3d3c42e5aac5ba805825da76410c181273ba90b1",
        persist="false",
        extra_permissions="",
    ):
        workflow = root / ".github/workflows/repository-docs.yml"
        workflow.parent.mkdir(parents=True, exist_ok=True)
        workflow.write_text(
            "on:\n  pull_request:\n  push:\n    branches: [main]\n"
            "permissions:\n  contents: read\n"
            + (f"  {extra_permissions}\n" if extra_permissions else "")
            + "jobs:\n  docs:\n"
            f"    steps:\n      - uses: actions/checkout@{checkout_ref}\n"
            f"        with:\n          persist-credentials: {persist}\n",
            encoding="utf-8",
        )
        dependabot = root / ".github/dependabot.yml"
        dependabot.write_text(
            "version: 2\nupdates:\n  - package-ecosystem: github-actions\n"
            "    directory: /\n    schedule:\n      interval: weekly\n",
            encoding="utf-8",
        )

    def test_workflow_security_accepts_pinned_read_only_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            validator.validate_workflow_security(root)

    def test_workflow_security_rejects_mutable_checkout_tag(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root, checkout_ref="v4")
            with self.assertRaisesRegex(ValueError, "full commit SHA"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_persisted_checkout_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root, persist="true")
            with self.assertRaisesRegex(ValueError, "persist-credentials: false"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_credentials_setting_outside_with(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            content = workflow.read_text(encoding="utf-8").replace(
                "        with:\n          persist-credentials: false\n",
                "        env:\n          persist-credentials: false\n",
            )
            workflow.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "persist-credentials: false"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_additional_write_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root, extra_permissions="issues: write")
            with self.assertRaisesRegex(ValueError, "permissions must be limited"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_job_level_permissions_override(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8").replace(
                    "jobs:\n  docs:\n",
                    "jobs:\n  docs:\n    permissions:\n      contents: write\n",
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "job-level permissions overrides"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_unpinned_non_checkout_action(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8")
                + "      - uses: example/other-action@v1\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "every remote GitHub Action"):
                validator.validate_workflow_security(root)

    def test_workflow_security_accepts_pinned_non_checkout_action(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8")
                + "      - uses: example/other-action@0123456789abcdef0123456789abcdef01234567\n",
                encoding="utf-8",
            )
            validator.validate_workflow_security(root)

    def test_workflow_security_rejects_unapproved_schedule_trigger(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8").replace(
                    "on:\n  pull_request:",
                    "on:\n  schedule:\n    - cron: '0 0 * * 1'\n  pull_request:",
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "limited to pull_request and push"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_push_to_non_main_branch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8").replace(
                    "branches: [main]",
                    "branches: [develop]",
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "push trigger must be limited to main"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_pull_request_target_trigger(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                "on:\n  pull_request_target:\n"
                + workflow.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "pull_request_target"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_workflow_run_trigger(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                "on:\n  workflow_run:\n"
                + workflow.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "workflow_run"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_duplicate_permissions_blocks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8") + "\npermissions:\n  issues: write\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "exactly one permissions block"):
                validator.validate_workflow_security(root)

    def test_workflow_security_does_not_accept_credentials_setting_from_another_step(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            content = workflow.read_text(encoding="utf-8")
            content = content.replace("          persist-credentials: false\n", "")
            content += (
                "      - name: unrelated step\n"
                "        run: echo safe\n"
                "        env:\n"
                "          persist-credentials: false\n"
            )
            workflow.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "every actions/checkout use"):
                validator.validate_workflow_security(root)

    def test_workflow_security_rejects_additional_unpinned_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_workflow_security_files(root)
            workflow = root / ".github/workflows/repository-docs.yml"
            workflow.write_text(
                workflow.read_text(encoding="utf-8")
                + "      - uses: actions/checkout@v4\n"
                + "        with:\n          persist-credentials: false\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "every actions/checkout use"):
                validator.validate_workflow_security(root)


    def make_status_accounting_docs(self, root, statuses=None):
        statuses = statuses or ["Blocked"] * 24
        docs = root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        roadmap = (
            "## Module accounting\n"
            "- **Total modules:** 24\n"
            f"- **Built:** {statuses.count('Built')} verified\n"
            f"- **In progress:** {statuses.count('In progress')}\n"
            f"- **Remaining:** {24 - statuses.count('Built')}\n"
            f"- **Blocked:** {statuses.count('Blocked')}\n"
        )
        register = (
            "| Metric | Count | Basis |\n|---|---:|---|\n"
            "| Total target modules | 24 | baseline |\n"
            f"| Built | {statuses.count('Built')} | verified |\n"
            f"| In progress | {statuses.count('In progress')} | active |\n"
            f"| Remaining | {24 - statuses.count('Built')} | not built |\n"
            f"| Blocked | {statuses.count('Blocked')} | gated |\n\n"
            "| ID | Module | Scope | Dependencies | Status | Evidence |\n"
            "|---|---|---|---|---|---|\n"
        )
        for number, status in enumerate(statuses, 1):
            register += f"| OQ-{number:02d} | Module | Scope | Dependency | {status} | Evidence |\n"
        (root / "ROADMAP.md").write_text(roadmap, encoding="utf-8")
        (docs / "MODULE_REGISTER.md").write_text(register, encoding="utf-8")
        (root / "README.md").write_text(
            "| Metric | Count |\n|---|---:|\n"
            "| Target modules in supplied blueprint | 24 |\n"
            f"| Verified built | {statuses.count('Built')} |\n"
            f"| In progress | {statuses.count('In progress')} |\n"
            f"| Remaining | {24 - statuses.count('Built')} |\n",
            encoding="utf-8",
        )

    def test_module_status_accounting_accepts_24_blocked_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_status_accounting_docs(root)
            validator.validate_module_accounting(root)

    def test_module_status_accounting_rejects_readme_built_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_status_accounting_docs(root)
            readme = root / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8").replace("Verified built | 0", "Verified built | 1"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "module accounting drift for Verified built"):
                validator.validate_module_accounting(root)

    def test_module_status_accounting_rejects_readme_remaining_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_status_accounting_docs(root)
            readme = root / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8").replace("Remaining | 24", "Remaining | 23"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "module accounting drift for Remaining"):
                validator.validate_module_accounting(root)

    def test_module_status_accounting_rejects_summary_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_status_accounting_docs(root)
            roadmap = root / "ROADMAP.md"
            roadmap.write_text(
                roadmap.read_text(encoding="utf-8").replace("**Blocked:** 24", "**Blocked:** 23"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "module accounting drift for Blocked"):
                validator.validate_module_accounting(root)

    def test_module_status_accounting_rejects_duplicate_module_status(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_status_accounting_docs(root)
            register = root / "docs/MODULE_REGISTER.md"
            with register.open("a", encoding="utf-8") as file:
                file.write("| OQ-01 | Duplicate | Scope | Dependency | Built | Evidence |\n")
            with self.assertRaisesRegex(ValueError, "exactly one status row"):
                validator.validate_module_accounting(root)



class AcceptanceDependencyTests(unittest.TestCase):
    def make_acceptance_doc(self, root, dependency_override=None):
        docs = root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        rows = []
        for number in range(1, 25):
            module_id = f"OQ-{number:02d}"
            dependency = "Approved architecture" if number == 1 else "OQ-01"
            if dependency_override and module_id == dependency_override[0]:
                dependency = dependency_override[1]
            rows.append(f"| {module_id} | Module | {dependency} | Criteria |")
        (docs / "MODULE_ACCEPTANCE_CRITERIA.md").write_text(
            "# Acceptance matrix\n\n" + "\n".join(rows) + "\n", encoding="utf-8"
        )

    def test_acceptance_matrix_rejects_empty_module_name(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root)
            path = root / "docs/MODULE_ACCEPTANCE_CRITERIA.md"
            content = path.read_text(encoding="utf-8").replace(
                "| OQ-03 | Module | OQ-01 | Criteria |",
                "| OQ-03 |  | OQ-01 | Criteria |",
            )
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "empty module name"):
                validator.validate_module_acceptance_criteria(root)

    def test_acceptance_matrix_rejects_empty_dependency_field(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root)
            path = root / "docs/MODULE_ACCEPTANCE_CRITERIA.md"
            content = path.read_text(encoding="utf-8").replace(
                "| OQ-03 | Module | OQ-01 | Criteria |",
                "| OQ-03 | Module |  | Criteria |",
            )
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "empty draft prerequisite dependencies"):
                validator.validate_module_acceptance_criteria(root)

    def test_acceptance_matrix_rejects_empty_acceptance_criteria(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root)
            path = root / "docs/MODULE_ACCEPTANCE_CRITERIA.md"
            content = path.read_text(encoding="utf-8").replace(
                "| OQ-03 | Module | OQ-01 | Criteria |",
                "| OQ-03 | Module | OQ-01 |  |",
            )
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "empty draft acceptance criteria"):
                validator.validate_module_acceptance_criteria(root)

    def test_acceptance_dependencies_accept_known_module_references(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root)
            validator.validate_acceptance_dependencies(root)

    def test_acceptance_dependencies_reject_unknown_module_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root, ("OQ-03", "OQ-25"))
            with self.assertRaisesRegex(ValueError, "unknown module prerequisite.*OQ-25"):
                validator.validate_acceptance_dependencies(root)

    def test_acceptance_dependencies_reject_self_dependency(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root, ("OQ-03", "OQ-03"))
            with self.assertRaisesRegex(ValueError, "cannot depend on itself: OQ-03"):
                validator.validate_acceptance_dependencies(root)

    def test_acceptance_dependencies_reject_missing_module_row(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root)
            path = root / "docs/MODULE_ACCEPTANCE_CRITERIA.md"
            path.write_text("\n".join(path.read_text(encoding="utf-8").splitlines()[:-1]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly one row"):
                validator.validate_acceptance_dependencies(root)


    def test_acceptance_dependencies_reject_circular_prerequisites(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_acceptance_doc(root)
            path = root / "docs/MODULE_ACCEPTANCE_CRITERIA.md"
            content = path.read_text(encoding="utf-8").replace(
                "| OQ-01 | Module | Approved architecture | Criteria |",
                "| OQ-01 | Module | OQ-02 | Criteria |",
            )
            content = content.replace(
                "| OQ-02 | Module | OQ-01 | Criteria |",
                "| OQ-02 | Module | OQ-01 | Criteria |",
            )
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "circular module prerequisites"):
                validator.validate_acceptance_dependencies(root)


if __name__ == "__main__":
    unittest.main()
