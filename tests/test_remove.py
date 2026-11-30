import unittest

from notes.store import Store


class RemoveTest(unittest.TestCase):
    def test_a_removed_note_is_gone(self) -> None:
        store = Store()
        kept = store.add("keep this")
        gone = store.add("drop this")
        self.assertTrue(store.remove(gone["id"]))
        self.assertEqual([note["id"] for note in store.all()], [kept["id"]])

    def test_removing_a_note_that_is_not_there_says_so(self) -> None:
        self.assertFalse(Store().remove(7))
