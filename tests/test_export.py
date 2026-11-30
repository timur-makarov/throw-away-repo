import unittest

from notes.export import as_toml
from notes.store import Store


class ExportTest(unittest.TestCase):
    def test_each_note_is_a_table(self) -> None:
        store = Store()
        store.add("write the report")
        self.assertIn('title = "write the report"', as_toml(store))
