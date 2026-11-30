import assert from "node:assert/strict";
import { test } from "node:test";

import { Notes } from "../src/notes.ts";

test("a note's title is found by its number", () => {
  const notes = new Notes();
  notes.add("write the report");
  assert.equal(notes.title(1), "write the report");
});

test("a number no note has is refused", () => {
  assert.throws(() => new Notes().title(9), /there is no note 9/);
});
