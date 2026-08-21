import tempfile
import unittest
from email import policy
from email.parser import BytesParser
from pathlib import Path

from seminar_agent.calendar import render_ics
from seminar_agent.mail import build_announcement_message, write_message
from seminar_agent.models import load_talks


FIXTURES = Path(__file__).parent / "fixtures"


class CalendarMailTests(unittest.TestCase):
    def setUp(self):
        self.talk = load_talks(FIXTURES / "talk.toml")[0]

    def test_ics_is_stable_request(self):
        ics = render_ics(self.talk)
        self.assertIn("METHOD:REQUEST\r\n", ics)
        self.assertIn(f"UID:{self.talk.uid}\r\n", ics)
        self.assertIn("DTSTART;TZID=Europe/Helsinki:20260916T141500", ics)

    def test_eml_round_trip_contains_calendar(self):
        message = build_announcement_message(
            self.talk,
            sender="organizer@example.org",
            recipient="seminar@example.org",
            template="{speaker}\n{title}\n{date_display}\n{start_time}\n{timezone}\n{location}\n{online_url}\n{abstract}\n{affiliation_clause}",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_message(message, Path(directory) / "message.eml")
            parsed = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
        attachments = list(parsed.iter_attachments())
        self.assertEqual(parsed["X-Seminar-Talk-ID"], self.talk.talk_id)
        self.assertEqual(len(attachments), 1)
        self.assertEqual(attachments[0].get_content_type(), "text/calendar")


if __name__ == "__main__":
    unittest.main()
