"""A count of the notes in a store."""

from notes.store import Store


def count(store: Store) -> dict[str, int]:
    """How many notes are done and how many are open."""
    notes = store.all()
    done = sum(1 for note in notes if note["done"])
    return {"done": done, "open": len(notes) - done}
