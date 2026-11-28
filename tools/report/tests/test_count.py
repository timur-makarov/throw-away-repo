import unittest

from notes_report import count

from notes.store import Store


class CountTest(unittest.TestCase):
    def test_a_new_note_is_open(self) -> None:
        store = Store()
        store.add("write the report")
        self.assertEqual(count(store), {"done": 0, "open": 1})
