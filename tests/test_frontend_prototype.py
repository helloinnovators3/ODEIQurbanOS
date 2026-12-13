"""Structural regression checks for the browser-only frontend prototype."""
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PROTOTYPE = ROOT / "prototypes" / "frontend" / "index.html"


class DocumentParser(HTMLParser):
    VOID_ELEMENTS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.external_scripts = []
        self.inline_scripts = []
        self.in_script = False
        self.landmarks = set()
        self.element_stack = []
        self.id_text = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element_id = attrs.get("id")
        if element_id:
            self.id_text.setdefault(element_id, [])
        if tag not in self.VOID_ELEMENTS:
            self.element_stack.append((tag, element_id))
        if tag == "script":
            self.in_script = True
            if attrs.get("src"):
                self.external_scripts.append(attrs["src"])
        if tag in {"main", "nav", "header", "aside"}:
            self.landmarks.add(tag)

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
        for index in range(len(self.element_stack) - 1, -1, -1):
            if self.element_stack[index][0] == tag:
                del self.element_stack[index:]
                break

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data):
        if self.in_script:
            self.inline_scripts.append(data)
        for _, element_id in self.element_stack:
            if element_id:
                self.id_text[element_id].append(data)


class FrontendPrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PROTOTYPE.read_text(encoding="utf-8")
        cls.parser = DocumentParser()
        cls.parser.feed(cls.html)
        cls.parser.close()

    def test_document_parser_does_not_assign_text_to_void_elements(self):
        parser = DocumentParser()
        parser.feed(
            '<input id="empty-control">'
            '<span id="label">Label text</span>'
            '<br>'
            '<p id="later">Later text</p>'
        )
        parser.close()

        self.assertEqual(parser.id_text["empty-control"], [])
        self.assertEqual(" ".join(parser.id_text["label"]), "Label text")
        self.assertEqual(" ".join(parser.id_text["later"]), "Later text")

    def test_document_parses_and_has_semantic_landmarks(self):
        self.assertIn("<!doctype html>", self.html.lower())
        self.assertTrue({"main", "nav", "header", "aside"}.issubset(self.parser.landmarks))

    def test_all_24_module_identifiers_are_present_once_in_registry(self):
        identifiers = re.findall(r'\["(OQ-\d{2})","', self.html)
        self.assertEqual(len(identifiers), 24)
        self.assertEqual(set(identifiers), {f"OQ-{number:02d}" for number in range(1, 25)})

    def test_prototype_is_explicitly_non_operational(self):
        self.assertIn("PROTOTYPE ONLY", self.html)
        self.assertIn("Live execution is unavailable", self.html)
        self.assertIn("no backend", self.html.lower())
        self.assertIn("disabled", self.html.lower())

    def test_no_external_scripts_or_network_clients_are_added(self):
        self.assertEqual(self.parser.external_scripts, [])
        self.assertNotRegex(self.html, r"\b(fetch|XMLHttpRequest|WebSocket)\s*\(")

    def test_inline_javascript_parses_with_node_when_available(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node.js is not installed in this test environment")
        self.assertGreaterEqual(len(self.parser.inline_scripts), 2)
        for index, script in enumerate(self.parser.inline_scripts):
            with self.subTest(script=index):
                with tempfile.NamedTemporaryFile(
                    mode="w", suffix=".js", encoding="utf-8"
                ) as source:
                    source.write(script)
                    source.flush()
                    result = subprocess.run(
                        [node, "--check", source.name],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                self.assertEqual(result.returncode, 0, result.stderr)


    def test_interactive_elements_declare_explicit_types_and_fragment_targets_are_unique(self):
        buttons = re.findall(r'<button\b([^>]*)>', self.html, flags=re.IGNORECASE)
        inputs = re.findall(r'<input\b([^>]*)>', self.html, flags=re.IGNORECASE)
        self.assertTrue(buttons)
        self.assertTrue(inputs)
        for index, attributes in enumerate(buttons):
            with self.subTest(element="button", index=index):
                self.assertRegex(attributes, r"\btype\s*=\s*['\"]button['\"]")
        for index, attributes in enumerate(inputs):
            with self.subTest(element="input", index=index):
                self.assertRegex(attributes, r"\btype\s*=\s*['\"](text|search|checkbox)['\"]")

        identifiers = re.findall(r"\bid=['\"]([^'\"]+)['\"]", self.html)
        self.assertEqual(len(identifiers), len(set(identifiers)), "HTML IDs must be unique")
        fragment_targets = re.findall(r"\bhref=['\"]#([^'\"]+)['\"]", self.html)
        for target in fragment_targets:
            with self.subTest(fragment=target):
                self.assertIn(target, identifiers)


    def test_initial_deep_link_runs_after_mobile_navigation_controls_initialize(self):
        menu_controls = self.html.index("const menuButton=document.getElementById('menuBtn')")
        close_helper = self.html.index("function closeMobileNavigation(restoreFocus=true)")
        initial_route = self.html.index("const initialPage=pageFromLocation()")
        self.assertLess(menu_controls, initial_route)
        self.assertLess(close_helper, initial_route)
        self.assertIn("if(initialPage)window.setPage(initialPage,{updateHistory:false})", self.html)

    def test_programmatic_navigation_rejects_unknown_route_names(self):
        self.assertIn("const knownPages=new Set(", self.html)
        self.assertIn("modules.forEach(module=>{knownPages.add(module[0]);knownPages.add(module[1]);})", self.html)
        self.assertIn("if(typeof name!=='string'||!knownPages.has(name))return false", self.html)
        self.assertIn("return requested&&knownPages.has(requested)?requested:null", self.html)
        self.assertIn("return true;", self.html)

    def test_frontend_navigation_supports_deep_links_and_browser_history(self):
        self.assertIn("function pageFromLocation()", self.html)
        self.assertIn("new URLSearchParams(location.hash.slice(1))", self.html)
        self.assertIn("history.pushState({page:name}", self.html)
        self.assertIn("window.addEventListener('popstate'", self.html)
        self.assertIn("window.setPage(initialPage,{updateHistory:false})", self.html)
        self.assertIn("options.updateHistory!==false", self.html)


    def test_overview_navigation_restores_content_without_forced_reload(self):
        self.assertIn("const overviewMarkup=document.getElementById('pageRoot').innerHTML", self.html)
        self.assertIn("function renderOverview()", self.html)
        self.assertIn("if(name==='Overview')renderOverview()", self.html)
        self.assertIn("else{", self.html)
        self.assertIn("if(location.hash)history.replaceState", self.html)
        self.assertNotIn("location.reload()", self.html)
        self.assertIn('<h1 tabindex="-1">', self.html)

    def test_buttons_and_inputs_have_accessible_names(self):
        buttons = re.findall(
            r'<button\b([^>]*)>([\s\S]*?)</button>',
            self.html,
            flags=re.IGNORECASE,
        )
        self.assertTrue(buttons)
        for index, (attributes, content) in enumerate(buttons):
            visible_text = re.sub(r"<[^>]*>", " ", content)
            visible_text = re.sub(r"\s+", " ", visible_text).strip()
            has_accessible_attribute = re.search(
                r'\b(aria-label|aria-labelledby|title)\s*=',
                attributes,
                flags=re.IGNORECASE,
            )
            with self.subTest(control="button", index=index):
                self.assertTrue(
                    visible_text or has_accessible_attribute,
                    "Every button must expose a non-empty accessible name",
                )

        inputs = re.findall(r'<input\b([^>]*)>', self.html, flags=re.IGNORECASE)
        for index, attributes in enumerate(inputs):
            with self.subTest(control="input", index=index):
                self.assertRegex(
                    attributes,
                    r'\b(aria-label|aria-labelledby)\s*=',
                )



    def test_accessibility_id_references_and_explicit_names_are_valid(self):
        identifiers = set(re.findall(r"\bid=['\"]([^'\"]+)['\"]", self.html))
        self.assertTrue(identifiers, "The document must expose stable IDs")
        for index, value in enumerate(re.findall(r"\baria-label=['\"]([^'\"]*)['\"]", self.html)):
            with self.subTest(attribute="aria-label", index=index):
                self.assertTrue(value.strip(), "aria-label must not be empty")

        for attribute in ("aria-labelledby", "aria-controls", "aria-describedby"):
            values = re.findall(
                rf"\b{attribute}=['\"]([^'\"]*)['\"]",
                self.html,
            )
            for index, value in enumerate(values):
                self.assertTrue(value.strip(), f"{attribute} must not be empty")
                for reference in value.split():
                    with self.subTest(attribute=attribute, index=index, reference=reference):
                        self.assertIn(reference, identifiers, f"{attribute} must reference an existing ID")

        label_targets = re.findall(r"\bfor=['\"]([^'\"]+)['\"]", self.html)
        for target in label_targets:
            with self.subTest(label_for=target):
                self.assertIn(target, identifiers, "Every explicit label target must exist")

    def test_accessible_name_fallbacks_are_nonempty_and_resolve_to_text(self):
        for index, value in enumerate(re.findall(r'\btitle=[\'\"]([^\'\"]*)[\'\"]', self.html)):
            with self.subTest(attribute="title", index=index):
                self.assertTrue(value.strip(), "title must not be empty when used as a name or description")

        for index, value in enumerate(re.findall(r'\baria-labelledby=[\'\"]([^\'\"]*)[\'\"]', self.html)):
            self.assertTrue(value.strip(), "aria-labelledby must not be empty")
            for reference in value.split():
                with self.subTest(attribute="aria-labelledby", index=index, reference=reference):
                    self.assertIn(reference, self.parser.id_text)
                    accessible_text = " ".join(self.parser.id_text[reference]).strip()
                    self.assertTrue(accessible_text, "aria-labelledby targets must contain accessible text")

    def test_mobile_navigation_drawer_traps_focus_and_restores_the_trigger(self):
        self.assertIn('id="closeMenuBtn"', self.html)
        self.assertIn('id="sidebarBackdrop"', self.html)
        self.assertIn("function openMobileNavigation()", self.html)
        self.assertIn("function closeMobileNavigation(restoreFocus=true)", self.html)
        self.assertIn("sidebar.addEventListener('keydown'", self.html)
        self.assertIn("const focusable=[...sidebar.querySelectorAll(", self.html)
        self.assertNotIn("const focusable=[closeMenuButton,...sidebar.querySelectorAll(", self.html)
        self.assertIn("event.shiftKey&&document.activeElement===first", self.html)
        self.assertIn("document.activeElement===last", self.html)
        self.assertIn("sidebarBackdrop.addEventListener('click'", self.html)
        self.assertIn("document.body.style.overflow='hidden'", self.html)
        self.assertIn("document.body.style.overflow=''", self.html)
        self.assertIn("menuButton.focus()", self.html)

    def test_skip_link_and_programmatic_navigation_keep_a_visible_focus_indicator(self):
        self.assertIn("#pageRoot:focus .page-head h1", self.html)
        self.assertIn(".page-head h1:focus{outline:3px solid var(--accent)", self.html)
        self.assertIn("outline-offset:4px", self.html)

    def test_skip_link_navigation_and_mobile_menu_accessibility(self):
        self.assertIn('class="skip-link" href="#pageRoot"', self.html)
        self.assertIn('id="pageRoot" tabindex="-1"', self.html)
        self.assertIn('aria-controls="sidebar" aria-expanded="false"', self.html)
        self.assertIn("event.key==='Escape'&&sidebar.classList.contains('open')", self.html)
        self.assertIn("menuButton.focus()", self.html)
        self.assertIn("aria-current','page'", self.html)

    def test_global_search_uses_accessible_combobox_active_descendant_pattern(self):
        self.assertIn('role="combobox"', self.html)
        self.assertIn('aria-haspopup="listbox"', self.html)
        self.assertIn('role="listbox"', self.html)
        self.assertIn("function setActiveSearchOption(index)", self.html)
        self.assertIn("aria-activedescendant", self.html)
        self.assertIn("searchInput.setAttribute('aria-activedescendant',active.id)", self.html)
        self.assertIn("option.setAttribute('aria-selected','false')", self.html)
        self.assertIn("event.key==='Home'", self.html)
        self.assertIn("event.key==='End'", self.html)
        self.assertIn("event.key==='ArrowDown'", self.html)
        self.assertIn("event.key==='ArrowUp'", self.html)
        self.assertNotIn("function focusSearchOption(index)", self.html)
        self.assertNotIn("option.setAttribute('role','option');option.type='button'", self.html)
        self.assertIn("searchResults.addEventListener('click'", self.html)
        self.assertIn("empty.setAttribute('role','status')", self.html)

    def test_global_search_covers_all_modules_from_every_workspace(self):
        self.assertIn('aria-controls="globalSearchResults"', self.html)
        self.assertIn('role="listbox"', self.html)
        self.assertIn("modules.filter(module=>module.join(' ').toLowerCase().includes(query))", self.html)
        self.assertIn("option.dataset.page=module[1]", self.html)
        self.assertIn("event.key==='ArrowDown'", self.html)
        self.assertIn("event.key==='Escape'", self.html)

    def test_primary_action_accent_contrast_meets_wcag_aa_in_both_themes(self):
        def luminance(color):
            channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
            linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        dark = re.search(r":root\{[^}]*--accent:(#[0-9a-fA-F]{6});--accent-contrast:(#[0-9a-fA-F]{6})", self.html)
        light = re.search(r':root\[data-theme="light"\]\{[^}]*--accent:(#[0-9a-fA-F]{6});--accent-contrast:(#[0-9a-fA-F]{6})', self.html)
        self.assertIsNotNone(dark, "Dark theme must declare accent and contrast tokens")
        self.assertIsNotNone(light, "Light theme must declare accent and contrast tokens")

        for theme, match in (("dark", dark), ("light", light)):
            foreground, background = match.groups()[1], match.groups()[0]
            values = sorted((luminance(foreground), luminance(background)))
            contrast = (values[1] + 0.05) / (values[0] + 0.05)
            with self.subTest(theme=theme):
                self.assertGreaterEqual(contrast, 4.5, "Primary action text must meet WCAG AA contrast")

    def test_semantic_text_tokens_meet_wcag_aa_on_primary_surfaces(self):
        def luminance(color):
            value = color.lstrip("#")
            if len(value) == 3:
                value = "".join(channel * 2 for channel in value)
            channels = [int(value[index:index + 2], 16) / 255 for index in (0, 2, 4)]
            linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        dark = re.search(r":root\\{([^}]*)\\}", self.html)
        light = re.search(r':root\\[data-theme="light"\\]\\{([^}]*)\\}', self.html)
        self.assertIsNotNone(dark, "Dark theme tokens must exist")
        self.assertIsNotNone(light, "Light theme tokens must exist")

        for theme, match in (("dark", dark), ("light", light)):
            tokens = dict(re.findall(r"(--[a-z0-9-]+):(#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?)", match.group(1)))
            for foreground_name in ("--text", "--muted", "--accent", "--accent2", "--warning", "--danger"):
                for background_name in ("--bg", "--surface", "--surface2"):
                    with self.subTest(theme=theme, foreground=foreground_name, background=background_name):
                        foreground = luminance(tokens[foreground_name])
                        background = luminance(tokens[background_name])
                        lighter, darker = sorted((foreground, background), reverse=True)
                        contrast = (lighter + 0.05) / (darker + 0.05)
                        self.assertGreaterEqual(contrast, 4.5, "Semantic text color must meet WCAG AA contrast")

    def test_primary_actions_keep_contrast_in_both_color_themes(self):
        self.assertIn("--accent-contrast:#071321", self.html)
        self.assertIn("--accent-contrast:#ffffff", self.html)
        self.assertIn("color:var(--accent-contrast)", self.html)
        self.assertIn(".btn.primary{background:var(--accent);border-color:var(--accent);color:var(--accent-contrast)", self.html)
        self.assertIn(".skip-link{", self.html)
        self.assertIn("background:var(--accent);color:var(--accent-contrast)", self.html)

    def test_theme_and_accessibility_preferences_persist_locally(self):
        self.assertIn('window.odeiPreferences={', self.html)
        self.assertIn('window.localStorage.getItem("odeiqurbanos.ui."+key)', self.html)
        self.assertIn('window.localStorage.setItem("odeiqurbanos.ui."+key,value)', self.html)
        self.assertIn('if(!["system","light","dark"].includes(preference))return false', self.html)
        for control in ("preferenceTheme", "preferenceWorkspace", "preferenceCompact", "preferenceReducedMotion"):
            with self.subTest(control=control):
                self.assertIn(f'id="{control}"', self.html)
        self.assertIn("window.odeiPreferences.set('density'", self.html)
        self.assertIn("window.odeiPreferences.set('motion'", self.html)
        self.assertIn("No credentials, account data or financial information are stored", self.html)

    def test_all_delegated_frontend_navigation_uses_the_history_aware_router(self):
        self.assertIn("window.setPage(nav.dataset.page)", self.html)
        self.assertIn("if(found)window.setPage(found[1])", self.html)
        self.assertNotIn("setPage(nav.dataset.page)", self.html.replace("window.setPage(nav.dataset.page)", ""))
        self.assertNotIn("if(found)setPage(found[1])", self.html)

    def test_saved_default_workspace_is_used_without_a_deep_link(self):
        self.assertIn("else if(savedWorkspace)window.setPage(workspaceLabels[savedWorkspace],{updateHistory:false})", self.html)
        self.assertIn("const savedWorkspace=window.odeiPreferences.get('workspace')", self.html)

    def test_invalid_initial_deep_links_are_normalized_to_overview(self):
        self.assertIn("const initialPage=pageFromLocation()", self.html)
        self.assertIn("else if(location.hash)history.replaceState", self.html)
        self.assertIn("location.pathname+location.search", self.html)

    def test_invalid_browser_history_routes_restore_overview(self):
        self.assertIn("window.addEventListener('popstate'", self.html)
        self.assertIn("else{\n  renderOverview();\n  if(location.hash)history.replaceState", self.html)
        self.assertIn("location.pathname+location.search", self.html)

    def test_theme_respects_system_preference_and_exposes_toggle_state(self):
        self.assertIn('id="themeBtn"', self.html)
        self.assertIn('aria-pressed="false"', self.html)
        self.assertIn('const systemTheme=window.matchMedia?.("(prefers-color-scheme: light)")', self.html)
        self.assertIn("function applyTheme(theme)", self.html)
        self.assertIn('themeButton.setAttribute("aria-pressed",String(selected==="light"))', self.html)
        self.assertIn('themeButton.setAttribute("aria-label",nextLabel)', self.html)
        self.assertIn('themeButton.addEventListener("click"', self.html)
        self.assertIn('systemTheme?.addEventListener("change"', self.html)
        self.assertIn("if(!themeOverridden)applyTheme(event.matches?", self.html)
        self.assertIn("themeOverridden=preference!==\"system\"", self.html)

    def test_responsive_accessible_and_reduced_motion_basics_exist(self):
        self.assertIn("@media(max-width:760px)", self.html)
        self.assertIn(":focus-visible", self.html)
        self.assertIn("prefers-reduced-motion:reduce", self.html)
        self.assertIn('aria-label="Main navigation"', self.html)
        self.assertIn('aria-live="polite"', self.html)

    def test_mac_demo_data_actions_are_present_but_disabled(self):
        action_lists = (
            '["Turn ON","Turn OFF","Hide","Show","Seed","Reset","Remove"]',
            "['Turn ON','Turn OFF','Hide','Show','Seed','Reset','Remove']",
        )
        disabled_button_template = '<button type="button" class="btn" disabled title="Not connected to an authorized backend">'
        controls = re.findall(r'<div class="demo-controls">(.+?)</div>', self.html)
        self.assertEqual(len(controls), 2, "Both MAC demo-data surfaces must expose their own lifecycle controls")
        for segment in controls:
            with self.subTest(segment=segment[:80]):
                self.assertTrue(any(actions + ".map(x=>" in segment for actions in action_lists))
                self.assertIn(disabled_button_template + "'+x+'</button>'", segment)
                for action in ("Turn ON", "Turn OFF", "Hide", "Show", "Seed", "Reset", "Remove"):
                    self.assertIn(action, segment)

    def test_workspace_perspectives_are_selectable_without_claiming_authorization(self):
        for perspective in (
            "Personal Trader", "Quant Research", "Strategy Developer",
            "Institutional", "Platform Administration", "Compliance &amp; Risk",
        ):
            self.assertIn(perspective, self.html)
        self.assertIn("navigation only", self.html)

    def test_major_workspaces_have_domain_specific_surfaces(self):
        for feature in (
            "Instrument watchlist", "Research assistant", "Experiment registry",
            "Strategy workspace", "Backtest configuration", "Simulation activity",
            "Risk control registry", "Order lifecycle", "Evidence catalogue",
            "Module delivery evidence", "Environment and secret registry",
        ):
            self.assertIn(feature, self.html)

    def test_data_and_execution_pages_fail_closed_without_services(self):
        for phrase in (
            "No live market feed", "No model connected", "No historical data source",
            "Live trading disabled", "Fail-closed prototype state", "Live routing disabled",
            "No portfolio ledger connected",
        ):
            self.assertIn(phrase, self.html)
        self.assertIn("disabled>Run backtest", self.html)

    def test_every_registered_module_has_a_named_drilldown_surface(self):
        for module_name in (
            "Quant Core", "Identity & Access", "Quant Administration",
            "Compliance & Governance", "Market Data Engine", "Market Intelligence",
            "Technical Analysis", "Quant Research Lab", "AI Quant Engine",
            "Strategy Studio", "Algorithmic Trading Engine", "Arbitrage Engine",
            "Backtesting Engine", "Paper Trading", "Order Management System",
            "Exchange & Broker Gateway", "Portfolio Management",
            "Risk Management Engine", "Quant Ledger", "Treasury & Settlement",
            "Strategy Marketplace", "Developer Platform", "Subscription & Billing",
            "Institutional & White Label",
        ):
            self.assertIn(module_name, self.html)
        self.assertIn("Object.assign(screens,{", self.html)


if __name__ == "__main__":
    unittest.main()
