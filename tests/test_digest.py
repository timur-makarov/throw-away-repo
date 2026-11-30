import hashlib
import unittest

from notes.store import Store


def fingerprint(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()


class DigestTest(unittest.TestCase):
    def test_a_renamed_note_has_another_fingerprint(self) -> None:
        store = Store()
        note = store.add("write the report")
        before = fingerprint(store.all()[0]["title"])
        store.rename(note["id"], "send the report")
        self.assertNotEqual(fingerprint(store.all()[0]["title"]), before)
