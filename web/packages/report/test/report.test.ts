import assert from "node:assert/strict";
import { test } from "node:test";

import { Notes } from "notes-zq7-core";

import { count } from "../src/report.ts";

test("a new note is open and a finished one is done", () => {
  const notes = new Notes();
  notes.add("write the report");
  notes.add("send it");
  notes.finish(1);
  assert.deepEqual(count(notes), { done: 1, open: 1 });
});
