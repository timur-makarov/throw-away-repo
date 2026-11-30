import unittest

from notes.where import default_path


class WhereTest(unittest.TestCase):
    def test_the_file_is_under_the_home_folder(self) -> None:
        self.assertEqual(default_path("/home/a"), "/home/a/.notes.db")


class DataPathTest(unittest.TestCase):
    def test_the_file_is_named_notes_db(self) -> None:
        from notes.where import data_path

        self.assertTrue(data_path().endswith("notes.db"))
