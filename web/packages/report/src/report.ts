import type { Notes } from "notes-zq7-core";

export function count(notes: Notes): { done: number; open: number } {
  const all = notes.all();
  const done = all.filter((note) => note.done).length;
  return { done, open: all.length - done };
}
