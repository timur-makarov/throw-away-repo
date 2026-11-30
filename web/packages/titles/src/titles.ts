import type { Notes } from "notes-zq7-core";

export function longestTitle(notes: Notes): string | undefined {
  let longest: string | undefined;
  for (const note of notes.all()) {
    if (longest === undefined || note.title.length > longest.length) {
      longest = note.title;
    }
  }
  return longest;
}
