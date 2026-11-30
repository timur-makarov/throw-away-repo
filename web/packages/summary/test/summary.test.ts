import assert from "node:assert/strict";
import { test } from "node:test";

import { Notes } from "notes-zq7-core";

import { summarize } from "../src/summary.ts";

test("the summary counts every note and the open ones", () => {
  const notes = new Notes();
  notes.add("write the report");
  notes.add("send it");
  notes.finish(1);
  assert.equal(summarize(notes), "2 notes, 1 open");
});
