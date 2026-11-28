"""Notes read from a file of lines."""

from notes.store import Store


def import_lines(store: Store, path: str) -> tuple[int, int]:
    """Add one note for each line the store accepts. Returns how many it added and skipped."""
    added = skipped = 0
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            try:
                store.add(line.strip())
            except ValueError:
                skipped += 1
                continue
            added += 1
    return added, skipped
