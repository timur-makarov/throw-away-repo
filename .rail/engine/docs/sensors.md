# Sensors

A sensor is a ship step backed by a tool: a duplication finder, a complexity counter, a linter with rules
stricter than `verify` asks of old code. A violation is one line of the tool's output. Only a violation on a
line the change adds fails the ship, so a sensor works from day one on a codebase that is already full of
what it looks for.

## The sensors every project has

They are on with no line in the config, and Rail installs their tools (`rail docs languages`).

| Sensor | Runs in | Fails a change that adds |
|---|---|---|
| `duplication` | the worktree | code that stands somewhere else in the tree too: 50 tokens and 10 lines or more, found by jscpd in source files of the languages it reads. A copy counts when more than half of its lines are new: two old copies fail nothing, nor does a line edited inside one |
| `complexity` | the worktree | a function the change takes over a cyclomatic complexity of 25: a new one, or one that was at or under 25 before. One that was over it already fails only when the change adds 5 or more. lizard counts |
| `python-lint` | each Python project's folder | an unused import or local (F401, F841), an exception swallowed (S110, E722) or caught as `Exception` (BLE001). ruff, with none of the project's settings |
| `typescript-lint` | each TypeScript project's folder | an unused variable or import, an empty block, `@ts-ignore`. oxlint, with Rail's settings and none of the project's |
| `rust-lint` | each Rust project's folder | `unwrap`, `expect`, `panic!`, `todo!`, `unimplemented!`, `dbg!` outside tests. Clippy |
| `go-lint` | each Go module's folder | unused code, an unused parameter, an error that is not checked (but that of `fmt.Fprint` and its kin), a type assertion that panics. golangci-lint, with Rail's settings and none of the project's |

- A violation in a test file fails none of them (`[tests] paths`, and each profile's test files).
- `sensors_off = ["complexity"]`, first in `.rail/config.toml`, turns one off by its id; `["*"]` turns all of
  them off.
- A `[[sensors]]` entry of the config with the same id takes the sensor's place. With it a project sets its own
  limit: `command = 'python3 "$RAIL_ENGINE/sensors/complexity.py" --cap 30 --grow 3'`, or
  `'python3 "$RAIL_ENGINE/sensors/duplication.py" --min-tokens 100 --min-lines 15'`. Add `tools = ["lizard"]`
  (or `["jscpd"]`) so the tool is still installed, and `tests = false` to keep test files out.
- The scripts and settings are the engine's own, in `.rail/engine/sensors/`, which a ticket changes only with a
  person's approval. The command reads them through `RAIL_ENGINE`.

The limits and the rules were set on past commits of open-source projects, as if each commit were a ticket
(`tests/past_commits.py` in Rail's repository): a sensor that fails many changes people wrote and projects
merged is asking for something else than what a careful change does.

## A project's own sensor

```toml
[[sensors]]
id = "words"
paths = ["src/**"]                 # runs only when the change touches these; every change when left out
command = 'python3 "$RAIL_SENSORS/find.py" src'
ok_exit = [0]                      # no violations; [0] when left out
violations_exit = [1]              # violations printed; [1] when left out
tests = true                       # false: a violation in a test file fails nothing; true when left out
fix = "Say it another way."
```

## How the step works

**One step, last.** `sensors` runs after `checks`, at ship and in CI, so `verify` and the Done Contract speak
first. Each sensor whose `paths` the change touches runs in the ticket's worktree, through the same shell and
within the same `timeout_secs` as a check. A failure counts toward the retry budget like any step
(`rail docs retries`). With no sensor due, the step is not run, and a project with every sensor off has no
such step. A language's sensor runs in each project of that language the change touches, in the project's folder.

**Before the ship.** `rail sensors NN`, or `rail sensors` in the ticket's worktree, runs the same sensors on
the change as the worktree has it now: edits that are not committed and files git does not track yet count as
the change. It keeps the same violations the step would, prints them the same way, and records nothing, so it
is no attempt and writes no event. A worker run started by `rail work` may call it. The build guide asks the
worker to run it before `rail advance`, as it runs the checks; the step at ship stays the one that counts.
In the model runs so far no worker ran it (`rail docs guides`), and each that was sent back by the step
mended the code in its next run.

**What a violation is.** A line of the output of the form `path:line: message`. A range (`path:12-18:`) and a
column (`path:12:5:`) are read too, colour codes are stripped, and a path may be absolute or start with `./`.
Any other line is ignored. Set the tool to print one violation a line, and turn off any cap it puts on
repeated findings, or a new violation can hide behind old ones.

**Only new code fails.** The engine keeps a violation when one of its lines is a line the change adds to the
base branch, and drops it when:

- the line is old, or the file is untouched: the sensor still printed it, and it fails nothing;
- git shows the line as part of a block that moved (the same block is removed elsewhere in the change). A
  block that was copied is new;
- the file is a lockfile or matches `[size] exclude`, as for the size count;
- a marker answers it (below).

**The tool reads the base branch's files.** The command gets three variables: `RAIL_SENSORS`, a folder holding
the base branch's copy of `.rail/sensors/`; `RAIL_MAP`, the base branch's `ARCHITECTURE.md`; and `RAIL_ENGINE`,
the engine's folder. Keep a
sensor's config and scripts in `.rail/sensors/` and name them through `RAIL_SENSORS`: a ticket that edits them
changes nothing for its own ship. `.rail/sensors/**` is in `person_paths`, as `.rail/config.toml` is, so a
ticket that changes a sensor is a person's to approve. `RAIL_BASE` and `RAIL_TICKET` are set as for a check.

**A sensor that is wrong about a line.** A comment `SENSOR(NN): why`, with the ticket's number, on the line
or on the line above it, makes the engine drop that line's violations:

```python
# SENSOR(41): the two parsers must stay apart, one reads untrusted input
```

No suppression of the tool itself is needed, so `no-new-suppressions` stays as it is. The seed's rule
`sensor-marker-names-its-ticket` refuses the marker without a number. The `sensors` step keeps what each
comment excused (`excused` in its event), and a comment the change adds raises the triage question
`sensor-exempt`: a run that did not write the change judges the reason before any review, and a reason that
does not hold comes back to the worker (`rail docs triage`). The briefs of the review and of the
security seat list each marker a change adds, and ask for the reason to be judged: a marker with no reason
that holds is a finding.

**Exit codes.** An exit in `ok_exit` passes. An exit in `violations_exit` has its output read. Any other exit
is `could_not_run`: nothing was checked, and it counts as an attempt. The brief then tells two cases apart.
For exit 127 or 126 the tool is missing, and the brief says to install it. For any other exit the tool
crashed, or its command or config is wrong, and the brief says so: a change that broke what the tool reads is
the agent's to fix, and the sensor itself is a person's. `rail doctor` lists each sensor whose tool is not on
the machine, before a ship finds out.

**Choosing a sensor.** A good one is fast, reads source text without a build, and reports a kind of mistake
that agents make and reviewers tire of: a second copy of code that exists, a function that grew past what one
reader holds. What must hold for the whole program belongs in `verify`; a sensor is for what should stop
getting worse.
