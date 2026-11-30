"""Where the notes live when no path is given."""

import os


def default_path(home: str) -> str:
    """The notes file under a home folder."""
    return os.path.join(home, ".notes.db")
