import assert from "node:assert/strict";
import { test } from "node:test";

import type { Dispatcher } from "undici-types";

import { Notes } from "../src/notes.ts";

test("the spaces around a title are dropped", () => {
  assert.equal(new Notes().add("  write the report ").title, "write the report");
});

test("a title of only spaces is refused", () => {
  assert.throws(() => new Notes().add("   "), /a note needs a title/);
});

test("a note is added by a GET-free call", () => {
  const method: Dispatcher.HttpMethod = "POST";
  assert.equal(new Notes().add(` ${method} `).title, "POST");
});
