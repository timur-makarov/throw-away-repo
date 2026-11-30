import escapeStringRegexp from "escape-string-regexp";
import invariant from "tiny-invariant";

type Note = { id: number; title: string; done: boolean };

export class Notes {
  private items: Note[] = [];

  add(given: string): Note {
    const title = given.trim();
    if (title === "") {
      throw new Error("a note needs a title");
    }
    const note: Note = { id: this.items.length + 1, title, done: false };
    this.items.push(note);
    return note;
  }

  title(id: number): string {
    const note = this.items.find((item) => item.id === id);
    invariant(note, `there is no note ${id}`);
    return note.title;
  }

  rename(id: number, given: string): boolean {
    const title = given.trim();
    if (title === "") {
      throw new Error("a note needs a title");
    }
    const note = this.items.find((item) => item.id === id);
    if (note === undefined) {
      return false;
    }
    note.title = title;
    return true;
  }

  find(word: string): Note[] {
    const pattern = new RegExp(`\\b${escapeStringRegexp(word)}\\b`, "i");
    return this.items.filter((note) => pattern.test(note.title)).map((note) => ({ ...note }));
  }

  all(): Note[] {
    return this.items.map((note) => ({ ...note }));
  }

  finish(id: number): boolean {
    const note = this.items.find((item) => item.id === id);
    if (note === undefined) {
      return false;
    }
    note.done = true;
    return true;
  }
}
