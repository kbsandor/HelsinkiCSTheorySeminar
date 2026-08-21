import unittest
from pathlib import Path

from seminar_agent.models import TalkError, load_talks


FIXTURES = Path(__file__).parent / "fixtures"


class TalkTests(unittest.TestCase):
    def test_loads_talks_and_computes_uid(self):
        talks = load_talks(FIXTURES / "talks.toml")
        self.assertEqual(len(talks), 2)
        self.assertEqual(talks[0].uid, "2026-09-16-ada-lovelace@theory-seminar.cs.aalto.fi")
        self.assertEqual(talks[1].missing_public_fields(), ["speaker", "title", "abstract"])

    def test_rejects_missing_talks(self):
        with self.assertRaises((TalkError, FileNotFoundError)):
            load_talks(FIXTURES / "missing.toml")


if __name__ == "__main__":
    unittest.main()
