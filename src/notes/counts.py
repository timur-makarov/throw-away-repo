"""Counts of notes as a person reads them."""

from humanize import intcomma


def count_text(count: int) -> str:
    """A count of notes, with thousands separated: 1,234 notes."""
    noun = "note" if count == 1 else "notes"
    return f"{intcomma(count)} {noun}"
