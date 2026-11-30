// The server as `pnpm start` runs it: started from the command line, here with the fault switched on.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

test("the server started from the command line answers, and its fault empties the list", async () => {
  const script = fileURLToPath(new URL("../bin/serve.mjs", import.meta.url));
  const child = spawn(process.execPath, [script, "0"], {
    env: { ...process.env, NOTES_FAULT: "1" },
  });
  const exited = once(child, "exit");
  try {
    const [said] = await Promise.race([
      once(child.stdout, "data"),
      exited.then(([code]) => assert.fail(`the server exited with ${code} before it listened`)),
    ]);
    const url = String(said).trim().replace("notes on ", "");
    const created = await fetch(`${url}/api/notes`, { method: "POST", body: '{"title":"a"}' });
    assert.equal(created.status, 201);
    assert.deepEqual(await (await fetch(`${url}/api/notes`)).json(), []);
  } finally {
    child.kill("SIGTERM");
  }
  const [code] = await exited;
  assert.equal(code, 0);
});
