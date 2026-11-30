import unittest

from notes.store import Store


class RenameTest(unittest.TestCase):
    def test_a_note_gets_its_new_title_trimmed(self) -> None:
        store = Store()
        note = store.add("write the report")
        self.assertTrue(store.rename(note["id"], "  send the report "))
        self.assertEqual(store.all()[0]["title"], "send the report")

    def test_an_empty_title_is_refused(self) -> None:
        store = Store()
        note = store.add("write the report")
        with self.assertRaises(ValueError):
            store.rename(note["id"], "   ")

    def test_there_is_no_note_to_rename(self) -> None:
        self.assertFalse(Store().rename(3, "send it"))
