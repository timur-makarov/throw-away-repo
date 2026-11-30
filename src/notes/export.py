"""The notes as a TOML document."""

import tomli_w

from notes.store import Store


def as_toml(store: Store) -> str:
    """Every note, as a TOML array of tables."""
    return tomli_w.dumps({"notes": [dict(note) for note in store.all()]})
