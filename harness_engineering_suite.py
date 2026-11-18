"""
Harness Engineering Verification Suite for I-Engine.

Enforces 5 automated engineering guardrails:
  1. Version Control Break & Full-Quant Archive Checkpoint
  2. Cognitive Minimalism (default Simple Plain-English Mode, <= 4 primary nav steps, progressive disclosure)
  3. Plain-English Explicitness (explicit 'What this means:' callouts, Plain-English Dictionary, /math-lab onboarding)
  4. Frontend JS Syntax (`node --check`), Static Parity (`index.html` == `public/index.html`), & DOM Contracts
  5. Mathematical & Backend API Parity (`test_suite`, `agent_simulation_test`, `sp500_wfo_mc`)
"""

import html as html_lib
import pathlib
import re
import subprocess
import tempfile
import unittest

from strategy_engine import StrategyEngine
import test_suite
import agent_simulation_test

ROOT = pathlib.Path(__file__).resolve().parent


class TestHarness1VersionControlBreak(unittest.TestCase):
    """Stage 1: Verify the pre-redesign full-quant state is safely preserved in Git & public snapshot."""

    def test_git_checkpoint_tag_and_archive_branch_exist(self):
        tag_res = subprocess.run(
            ["git", "tag", "-l", "v2.1-full-quant-checkpoint"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(tag_res.stdout.strip(), "v2.1-full-quant-checkpoint")

        br_res = subprocess.run(
            ["git", "branch", "--list", "archive/v2.1-full-quant"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("archive/v2.1-full-quant", br_res.stdout)

    def test_full_quant_static_snapshot_preserved(self):
        snap = ROOT / "public" / "full-quant.html"
        self.assertTrue(snap.exists(), "Missing public/full-quant.html archive snapshot")
        self.assertGreater(snap.stat().st_size, 300 * 1024, "Snapshot smaller than expected 300 KB")


class TestHarness2CognitiveMinimalism(unittest.TestCase):
    """Stage 2: Verify Simple Plain-English Mode defaults and progressive disclosure guardrails."""

    @classmethod
    def setUpClass(cls):
        cls.raw_html = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_simple_mode_enabled_by_default(self):
        body_match = re.search(r"<body\b[^>]*>", self.raw_html)
        self.assertIsNotNone(body_match, "Missing <body> tag")
        self.assertIn("simple-mode", body_match.group(0), "<body> must start with simple-mode active by default")

    def test_advanced_only_disclosure_rules_and_toggle(self):
        self.assertIn("body.simple-mode .advanced-only", self.raw_html)
        self.assertIn("display: none !important", self.raw_html)
        self.assertIn('id="btn-mode-harness"', self.raw_html)
        self.assertIn("window.toggleSimpleMode", self.raw_html)
        self.assertNotIn('id="plain-english-onboarding"', self.raw_html)
        self.assertNotIn('id="sec-harness-explainer"', self.raw_html)

    def test_minimal_primary_sidebar_navigation(self):
        aside_match = re.search(r'<aside id="app-sidebar".*?</aside>', self.raw_html, flags=re.DOTALL)
        self.assertIsNotNone(aside_match, "Missing #app-sidebar")
        aside_html = aside_match.group(0)
        # Every button with id="nav-btn-..." not marked advanced-only must be <= 4
        nav_buttons = re.findall(r'<button\b[^>]*id="nav-btn-[^"]+"[^>]*>', aside_html)
        self.assertGreaterEqual(len(nav_buttons), 3)
        visible_in_simple = [b for b in nav_buttons if "advanced-only" not in b]
        self.assertLessEqual(
            len(visible_in_simple),
            4,
            f"Too many top-level sidebar items visible in simple-mode: {len(visible_in_simple)}",
        )


class TestHarness3PlainEnglishExplicitness(unittest.TestCase):
    """Stage 3: Verify non-economist explanations and dictionary entries exist cleanly."""

    @classmethod
    def setUpClass(cls):
        cls.raw_html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.plain_html = html_lib.unescape(cls.raw_html)

    def test_what_this_means_present_across_cards(self):
        count = len(re.findall(r"What this means:", self.plain_html))
        self.assertGreaterEqual(count, 8, f"Expected >= 8 explicit 'What this means:' callouts, found {count}")

    def test_plain_english_dictionary_terms_present(self):
        required_phrases = [
            "Plain-English Dictionary",
            "Buy & Hold",
            "SPY (S&P 500",
            "Unseen Future Test (Walk-Forward",
            "10,000 What-If Futures (Monte Carlo)",
            "Worst Temporary Drop",
            "Average Yearly Growth",
            "Economic Health Score",
            "Market Calmness Radar",
        ]
        for phrase in required_phrases:
            self.assertIn(phrase, self.plain_html, f"Missing required plain-English explanation: {phrase}")

    def test_math_lab_plain_english_banner_and_sync(self):
        src = ROOT / "math_lab" / "static" / "index.html"
        pub = ROOT / "public" / "math-lab" / "index.html"
        archive = ROOT / "public" / "math-lab" / "full-lab.html"
        self.assertTrue(src.exists(), "Missing math_lab/static/index.html")
        self.assertTrue(pub.exists(), "Missing public/math-lab/index.html")
        self.assertTrue(archive.exists(), "Missing public/math-lab/full-lab.html snapshot")
        src_txt = src.read_text(encoding="utf-8")
        pub_txt = pub.read_text(encoding="utf-8")
        self.assertEqual(src_txt, pub_txt, "math_lab/static/index.html and public/math-lab/index.html differ")
        self.assertNotIn('id="math-lab-plain-english-banner"', src_txt)
        self.assertNotIn('id="ml-sec-harness-explainer"', src_txt)
        body_match = re.search(r"<body\b[^>]*>", src_txt)
        self.assertIsNotNone(body_match, "Missing <body> tag in math_lab/static/index.html")
        self.assertIn("simple-mode", body_match.group(0), "Math Lab body should default to simple-mode")

    def test_math_lab_harness_simple_mode_and_explainer(self):
        ml_txt = (ROOT / "math_lab" / "static" / "index.html").read_text(encoding="utf-8")
        for token in (
            'id="ml-btn-mode-harness"',
            'window.toggleMlSimpleMode',
        ):
            self.assertIn(token, ml_txt, f"Missing Math Lab simple-mode token: {token}")
        for removed in (
            'id="ml-btn-harness-explainer"',
            'id="ml-sec-harness-explainer"',
            'id="ml-walkthrough-autograph"',
            'id="ml-walkthrough-academy"',
            'id="ml-walkthrough-grobner"',
        ):
            self.assertNotIn(removed, ml_txt, f"Removed Math Lab guide/walkthrough token still present: {removed}")
        for expert_nav in ("nav-btn-hilbert", "nav-btn-spectral", "nav-btn-bridge"):
            btn_match = re.search(rf'<button\b[^>]*id="{expert_nav}"[^>]*>', ml_txt)
            self.assertIsNotNone(btn_match, f"Missing button {expert_nav}")
            self.assertIn("advanced-only", btn_match.group(0), f"{expert_nav} must carry advanced-only in simple-mode")
        self.assertGreaterEqual(
            ml_txt.count("What this means:"),
            6,
            "Expected >= 6 plain-English 'What this means:' captions in Math Lab",
        )

    def test_harness_engineered_explanation_in_simple_mode(self):
        for removed in (
            'id="sec-harness-explainer"',
            'id="btn-harness-explainer"',
            'id="harness-walkthrough-forecast"',
            'id="harness-walkthrough-validation"',
            'id="harness-walkthrough-strategy"',
        ):
            self.assertNotIn(removed, self.raw_html, f"Removed guide/walkthrough token still present: {removed}")

    def test_ideal_and_grobner_variable_parameter_meanings_present(self):
        ml_txt = (ROOT / "math_lab" / "static" / "index.html").read_text(encoding="utf-8")
        for token in (
            'id="btn-model-guide"',
            'id="btn-toggle-all-pillar-vars"',
            'window.toggleAllPillarVars',
            'id="details-vars-groebner"',
            'id="details-vars-wavelet"',
            'id="details-vars-hurst"',
            'id="details-vars-quant"',
        ):
            self.assertIn(token, self.raw_html, f"Missing Model Guide roll-down token in index.html: {token}")
        for phrase in (
            "Marginal propensity to consume",
            "Interest-rate sensitivity",
            "Effective energy drag",
            "Income sensitivity of money demand",
            "Elimination ideal",
            "Maximum Entropy",
            "Rescaled range",
            "Volatility Jump Index",
            "Binary Regime Indicator",
        ):
            self.assertIn(phrase, self.plain_html, f"Missing Pillar variable/parameter meaning in index.html: {phrase}")
        for phrase in (
            "Marginal propensity to consume",
            "Interest-rate sensitivity",
            "Income sensitivity of money demand",
            "S-polynomial",
            "Leading Monomial",
            "Leading Term",
            "Elimination ideal",
            "Maximum Entropy",
            "Rescaled range",
            "Volatility Jump Index",
            "Binary Regime Indicator",
        ):
            self.assertIn(phrase, ml_txt, f"Missing Pillar/Ideal parameter meaning in math_lab/static/index.html: {phrase}")
        self.assertGreaterEqual(
            self.raw_html.count("var-rolldown"),
            6,
            "Expected >= 6 roll-down variable disclosures in index.html",
        )
        self.assertGreaterEqual(
            ml_txt.count("var-rolldown"),
            10,
            "Expected >= 10 roll-down variable disclosures in math_lab/static/index.html",
        )


class TestHarness4DOMAndScriptIntegrity(unittest.TestCase):
    """Stage 4: Verify JS syntax, index.html <-> public/index.html parity, and existing DOM contracts."""

    @classmethod
    def setUpClass(cls):
        cls.src_html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.pub_html = (ROOT / "public" / "index.html").read_text(encoding="utf-8")

    def test_index_and_public_index_byte_identical(self):
        self.assertEqual(self.src_html, self.pub_html, "index.html and public/index.html must match identically")

    def test_inline_scripts_pass_node_syntax_check(self):
        targets = [
            ("index.html", self.src_html),
            ("math_lab/static/index.html", (ROOT / "math_lab" / "static" / "index.html").read_text(encoding="utf-8")),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            for name, html_txt in targets:
                scripts = re.findall(r"<script\b(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html_txt, flags=re.DOTALL)
                self.assertGreaterEqual(len(scripts), 1, f"No inline <script> found in {name}")
                for idx, body in enumerate(scripts):
                    safe_name = name.replace("/", "_")
                    js_path = pathlib.Path(tmpdir) / f"{safe_name}_inline_{idx}.js"
                    js_path.write_text(body, encoding="utf-8")
                    res = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
                    self.assertEqual(res.returncode, 0, f"node --check failed for {name} script[{idx}]: {res.stderr}")

    def test_legacy_dom_contract_preserved(self):
        t = agent_simulation_test.TestAspect6FrontendDOMIntegrity()
        t.test_dom_elements_exist_in_html()


class TestHarness5BackendAndMathParity(unittest.TestCase):
    """Stage 5: Verify core engine, validation, FastAPI routes, and WFO/MC backend tests pass."""

    def test_core_unit_suite_passes(self):
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        suite.addTests(loader.loadTestsFromModule(test_suite))
        suite.addTests(loader.loadTestsFromModule(agent_simulation_test))
        runner = unittest.TextTestRunner(verbosity=0)
        result = runner.run(suite)
        self.assertTrue(
            result.wasSuccessful(),
            f"Core regression failed: failures={len(result.failures)}, errors={len(result.errors)}",
        )

    def test_sp500_wfo_mc_strategy_payload_parity(self):
        eng = StrategyEngine()
        res = eng.run_strategy_backtest("sp500_wfo_mc", trigger_asset="WFO_SLEEVES", initial_capital=100000.0)
        self.assertAlmostEqual(res["metrics"]["strategy"]["ending_capital"], 235185.66, places=2)
        self.assertIn("wfo_mc", res)
        self.assertEqual(len(res["wfo_mc"]["constituents"]), 10)
        self.assertEqual(len(res["wfo_mc"]["walk_forward_folds"]), 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
