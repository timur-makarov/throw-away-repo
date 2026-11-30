"""Where the notes live when no path is given."""

import os

import platformdirs


def default_path(home: str) -> str:
    """The notes file under a home folder."""
    return os.path.join(home, ".notes.db")


def data_path() -> str:
    """The notes file in this user's data folder."""
    return os.path.join(platformdirs.user_data_dir("notes"), "notes.db")
