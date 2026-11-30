import unittest

from notes.versions import newer


class VersionsTest(unittest.TestCase):
    def test_the_format_is_newer_than_an_older_one(self) -> None:
        self.assertTrue(newer("1.0"))
        self.assertFalse(newer("2.0"))
