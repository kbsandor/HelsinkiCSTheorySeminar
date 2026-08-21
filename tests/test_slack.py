import unittest

from seminar_agent.slack import flatten_item


class SlackTests(unittest.TestCase):
    def test_flattens_typed_fields(self):
        item = {
            "id": "Rec123",
            "fields": [
                {"key": "Date", "date": ["2026-09-16"]},
                {"key": "Speaker", "text": "Ada Lovelace"},
            ],
        }
        self.assertEqual(flatten_item(item), {
            "slack_item_id": "Rec123",
            "Date": "2026-09-16",
            "Speaker": "Ada Lovelace",
        })

    def test_maps_column_ids_from_list_schema(self):
        item = {"id": "Rec123", "fields": [{"column_id": "ColDate", "date": ["2026-09-16"]}]}
        schema = [{"id": "ColDate", "key": "date_key", "name": "Date"}]
        self.assertEqual(flatten_item(item, schema)["Date"], "2026-09-16")


if __name__ == "__main__":
    unittest.main()
