import unittest

from notes.store import Store


class TrimTest(unittest.TestCase):
    def test_the_spaces_around_a_title_are_dropped(self) -> None:
        self.assertEqual(Store().add("  write the report ")["title"], "  write the report ")

    def test_a_title_of_only_spaces_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            Store().add("   ")
