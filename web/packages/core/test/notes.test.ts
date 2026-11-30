import assert from "node:assert/strict";
import { test } from "node:test";

import { Notes } from "../src/notes.ts";

test("a note is added open, with its title trimmed", () => {
  const notes = new Notes();
  assert.deepEqual(notes.add("  write the report "), {
    id: 1,
    title: "write the report",
    done: false,
  });
});

test("an empty title is refused", () => {
  assert.throws(() => new Notes().add("  "), /a note needs a title/);
});

test("a note is finished by its number", () => {
  const notes = new Notes();
  notes.add("write the report");
  assert.equal(notes.finish(1), true);
  assert.equal(notes.finish(2), false);
  assert.equal(notes.all()[0]?.done, true);
});
