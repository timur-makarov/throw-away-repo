# Architecture

A notes API: an HTTP server over a SQLite store. Standard library only. Beside it, the same notes in three more
languages, each a project of its own folder: a Go server, a Rust library with a command line, and a TypeScript
web app.

## Areas
| Area | Paths | Holds |
|---|---|---|
| notes | src/** | the store, the HTTP handler and the command that serves it |
| tests | tests/** | pytest: the store alone, and the API driven over a real socket |
| tools | tools/** | `report`, which counts the notes that are done and open |
| infra | infra/** | the bucket the export writes to |
| go | go/** | the notes in Go: a store, an HTTP API and the command that serves it |
| rust | rust/** | the notes in Rust: a library crate and a command-line crate |
| typescript | typescript/** | the notes in TypeScript: the notes, the API route and the page, and the Node server |
| web | web/** | an npm workspace: `packages/core`, the notes, and the packages that use it |
