"""The version of the notes format."""

from packaging.version import Version

FORMAT = Version("1.2")


def newer(than: str) -> bool:
    """Whether the notes format is newer than the given version."""
    return Version(than) < FORMAT
