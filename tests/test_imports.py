from notes.imports import import_lines
from notes.store import Store


def test_bad_lines_are_skipped_and_counted(tmp_path):
    path = tmp_path / "in.txt"
    path.write_text("one\n\n  \ntwo\n", encoding="utf-8")
    store = Store()
    assert import_lines(store, str(path)) == (2, 2)
    assert [n["title"] for n in store.all()] == ["one", "two"]
