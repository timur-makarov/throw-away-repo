import unittest

from notes.counts import count_text


class CountTextTest(unittest.TestCase):
    def test_thousands_are_separated(self) -> None:
        self.assertEqual(count_text(12345), "12,345 notes")

    def test_one_note_is_one_note(self) -> None:
        self.assertEqual(count_text(1), "1 note")
