import assert from "node:assert/strict";
import { test } from "vitest";

import { Notes } from "../src/notes.ts";

test("a finished note is no longer open", () => {
  const notes = new Notes();
  notes.add("write the report");
  notes.add("send it");
  notes.finish(1);
  assert.equal(notes.openCount(), 1);
});
