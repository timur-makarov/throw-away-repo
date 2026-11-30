import type { Notes } from "notes-zq7-core";

export function summarize(notes: Notes): string {
  const all = notes.all();
  const open = all.filter((note) => !note.done).length;
  return `${all.length} notes, ${open} open`;
}
