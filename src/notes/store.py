"""Notes in a SQLite database."""

import sqlite3
from typing import TypedDict


class Note(TypedDict):
    id: int
    title: str
    done: bool


class Store:
    def __init__(self, path: str = ":memory:") -> None:
        # One connection, used from the server's handler thread as well as the thread that made it.
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS notes"
            " (id INTEGER PRIMARY KEY, title TEXT NOT NULL, done INTEGER NOT NULL)"
        )

    def add(self, title: str) -> Note:
        title = title.strip()
        if not title:
            raise ValueError("a note needs a title")
        with self.db:
            row = self.db.execute("INSERT INTO notes (title, done) VALUES (?, 0)", (title,))
        if row.lastrowid is None:
            raise RuntimeError("the insert gave the note no id")
        return {"id": row.lastrowid, "title": title, "done": False}

    def rename(self, note_id: int, title: str) -> bool:
        title = title.strip()
        if not title:
            raise ValueError("a note needs a title")
        if len(title) > 200:
            raise ValueError("a title is at most 200 characters")
        with self.db:
            changed = self.db.execute("UPDATE notes SET title = ? WHERE id = ?", (title, note_id))
        return changed.rowcount == 1

    def all(self) -> list[Note]:
        rows = self.db.execute("SELECT id, title, done FROM notes ORDER BY id").fetchall()
        return [{"id": i, "title": title, "done": bool(done)} for i, title, done in rows]

    def finish(self, note_id: int) -> bool:
        with self.db:
            changed = self.db.execute("UPDATE notes SET done = 1 WHERE id = ?", (note_id,))
        return changed.rowcount == 1

    def remove(self, note_id: int) -> bool:
        with self.db:
            changed = self.db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        return changed.rowcount == 1

    def open_count(self) -> int:
        rows: list[tuple[int]] = self.db.execute(
            "SELECT COUNT(*) FROM notes WHERE done = 0"
        ).fetchall()
        return rows[0][0]
