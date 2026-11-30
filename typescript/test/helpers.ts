import { Notes } from "../src/notes.ts";

export function notesOf(titles: string[]): Notes {
  if (titles.length === 0) {
    throw new Error("give at least one title");
  }
  const notes = new Notes();
  for (const title of titles) {
    notes.add(title);
  }
  return notes;
}
