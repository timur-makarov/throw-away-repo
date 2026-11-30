import assert from "node:assert/strict";
import { test } from "node:test";

import type { Dispatcher } from "undici-types";

import { Notes } from "../src/notes.ts";

test("a note gets its new title, trimmed", () => {
  const notes = new Notes();
  notes.add("write the report");
  assert.equal(notes.rename(1, "  send the report "), true);
  assert.equal(notes.title(1), "send the report");
});

test("an empty title is refused", () => {
  const notes = new Notes();
  notes.add("write the report");
  assert.throws(() => notes.rename(1, "   "), /a note needs a title/);
});

test("there is no note to rename", () => {
  assert.equal(new Notes().rename(3, "send it"), false);
});

test("a method name is kept as it is given", () => {
  const method: Dispatcher.HttpMethod = "GET";
  assert.equal(method, "GET");
});
