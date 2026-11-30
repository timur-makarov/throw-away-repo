import assert from "node:assert/strict";
import { test } from "vitest";

import { Notes } from "../src/notes.ts";

test("the first title is the oldest note's", () => {
  const notes = new Notes();
  assert.equal(notes.firstTitle(), undefined);
  notes.add("write the report");
  notes.add("send it");
  assert.equal(notes.firstTitle(), "write the report");
});
