import unittest
from datetime import date
from pathlib import Path

from seminar_agent.dashboard import render_dashboard
from seminar_agent.models import load_talks
from seminar_agent.website import render_future_fragment, replace_generated_region, unified_diff


FIXTURES = Path(__file__).parent / "fixtures"


class DashboardWebsiteTests(unittest.TestCase):
    def setUp(self):
        self.talks = load_talks(FIXTURES / "talks.toml")

    def test_dashboard_surfaces_missing_fields(self):
        dashboard = render_dashboard(self.talks, today=date(2026, 9, 1))
        self.assertIn("speaker, title, abstract", dashboard)
        self.assertIn("No external action", dashboard)

    def test_replaces_only_marked_region(self):
        source = (FIXTURES / "website.html").read_text()
        proposed = replace_generated_region(source, render_future_fragment(self.talks))
        self.assertIn("Manually maintained history.", proposed)
        diff = unified_diff(source, proposed)
        self.assertIn("Analytical Engines", diff)

    def test_refuses_unmarked_page(self):
        with self.assertRaisesRegex(ValueError, "markers"):
            replace_generated_region("<html></html>", render_future_fragment(self.talks))


if __name__ == "__main__":
    unittest.main()
