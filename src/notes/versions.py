"""Versions of the notes file format."""

from packaging.version import Version


def newer(a: str, b: str) -> bool:
    """Whether format version a is newer than b."""
    return Version(a) > Version(b)
