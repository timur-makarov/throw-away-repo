import assert from "node:assert/strict";
import { test } from "node:test";

import { Notes } from "notes-zq7-core";

import { longestTitle } from "../src/titles.ts";

test("the longest title is found, and none in an empty list", () => {
  const notes = new Notes();
  assert.equal(longestTitle(notes), undefined);
  notes.add("send it");
  notes.add("write the report");
  notes.add("read");
  assert.equal(longestTitle(notes), "write the report");
});
