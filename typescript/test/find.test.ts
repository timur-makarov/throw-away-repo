import assert from "node:assert/strict";
import { test } from "node:test";

import { Notes } from "../src/notes.ts";

test("a word is found as it is written, dots and all", () => {
  const notes = new Notes();
  notes.add("read v1.2 notes");
  notes.add("read v1x2 notes");
  assert.deepEqual(
    notes.find("v1.2").map((note) => note.id),
    [1],
  );
});
