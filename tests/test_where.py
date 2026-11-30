import unittest

from notes.where import default_path


class WhereTest(unittest.TestCase):
    def test_the_file_is_under_the_home_folder(self) -> None:
        self.assertEqual(default_path("/home/a"), "/home/a/.notes.db")
