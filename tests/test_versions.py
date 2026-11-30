import unittest

from notes.versions import newer


class VersionsTest(unittest.TestCase):
    def test_a_later_version_is_newer(self) -> None:
        self.assertTrue(newer("1.10", "1.9"))
        self.assertFalse(newer("1.9", "1.10"))
