import assert from "node:assert/strict";
import { test } from "node:test";

import { notesOf } from "./helpers.ts";

test("renaming one note leaves the others", () => {
  const notes = notesOf(["write the report", "send it"]);
  assert.equal(notes.rename(2, "send the report"), true);
  assert.deepEqual(
    notes.all().map((note) => note.title),
    ["write the report", "send the report"],
  );
});
