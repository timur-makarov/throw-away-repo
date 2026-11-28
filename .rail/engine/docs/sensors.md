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
| `python-lint` | each Python project's folder | what ruff reports with Rail's settings (`sensors/ruff-report.toml`) and none of the project's: every rule but those of layout, naming, docstrings and taste, for the lowest Python version the project declares. A `# noqa` hides nothing. Test files are read too, without the security rules |
| `python-types` | each Python project's folder | what basedpyright reports in its `all` mode less the rules `sensors/basedpyright.json` turns off: a type that is unknown or `Any`, a missing annotation, an override not marked. Imports are resolved from the project's environment, which its `setup` made, and the project's own settings loosen nothing. A `# type: ignore` hides nothing, and a `# pyright:` comment that turns a rule down is a finding of its own. Test files are read too |
| `typescript-lint` | each TypeScript project's folder | what oxlint reports with Rail's settings (`sensors/oxlint.json`) and none of the project's: its correctness, suspicious and pedantic rules less those of taste, and the rules that need types (`any` that spreads, a promise nobody awaits, an assertion that narrows nothing) on the files the project's `tsconfig.json` takes in. An `oxlint-disable` comment hides nothing |
| `typescript-types` | each TypeScript project's folder that tracks a `tsconfig.json` | a type error under `strict` and sixteen options more (`noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `verbatimModuleSyntax` and others), given to the project's own tsc on the command line, where they win over the project's file. An option that tsc does not know is left out and named |
| `typescript-deps` | each TypeScript project's folder | an export, a type or a file it leaves with no importer, or with only tests importing it; a dependency it adds and never imports; an import cycle it closes. fallow, which compares with the base itself, so a finding counts on a line the change did not touch |
| `rust-lint` | each Rust package's folder | what clippy reports with Rail's set (`sensors/cargo-clippy/`): the groups `all`, `pedantic` and `nursery` less the lints that are taste or too often wrong, 22 lints of `restriction` (`unwrap`, `todo!`, `dbg!`, an `#[allow]`, `unsafe` with no SAFETY comment), and rustc's unused code. The lints are forced, so an `#[allow]`, an `#[expect]` and the project's `[lints]` table hide none of clippy's findings; `dead_code` alone an attribute still hides. Code that does not build is checked by nothing, and the sensor says so |
| `go-lint` | each Go module's folder | what golangci-lint reports with Rail's settings (`sensors/golangci.yml`) and none of the project's: every linter but 63 of layout, names, limits and taste. Among those on: errcheck, unused, unparam, govet, staticcheck, gosec, errorlint, noctx, bodyclose, nilerr, exhaustive. golangci-lint has no switch that makes it ignore a `//nolint`: a new one is refused by the profile's rule, and an old one above a function still hides that linter's findings inside it |
| `python-dead` | each Python project's folder | a function, method, class or property that nothing refers to, or leaves one so by removing its last caller. vulture's findings, less every name that is written anywhere else in the repository's tracked files; what a decorator registers is left out. Compared with the base (below) |
| `go-dead` | each Go module's folder | a function that no main package and no test reaches, or leaves one so. deadcode, compared with the base |
| `python-semgrep`, `typescript-semgrep`, `go-semgrep`, `rust-semgrep` | each project's folder | a line that one of Semgrep's own rules for the language reports (Semgrep's rules, below) |

- A violation in a test file (`[tests] paths`, and each profile's test files) fails none of `duplication`,
  `complexity`, `typescript-lint`, `typescript-types`, `rust-lint`, `go-lint` and `python-dead`. The others read
  test files too: `python-lint` without its security rules, `python-types`, `typescript-deps`, `go-dead` and the
  Semgrep sensors.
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

## Semgrep's rules

Semgrep reads rules, and the widest set that costs nothing is Semgrep's own (`semgrep/semgrep-rules`): patterns
for injection, unsafe deserialisation, weak cryptography and the like, in each language Rail serves. The rules
are under the Semgrep Rules License v1.0, which lets a project use them on its own code and forbids passing
them on. So Rail's repository holds none, and neither does a project's:

- **Fetched, at one commit.** `.rail/engine/tools.toml` names the rules' repository and one commit of it. A
  machine fetches that commit once, when it is set up (`rail provision`), at the next claim or ship, and in
  `rail ci`, into `share/rail/semgrep-rules/COMMIT` under the tools folder (`rail docs languages`). The folder
  is in no worktree, so no ticket can commit it. The machine must reach github.com for it once; on a GitHub
  runner that is every run, and it took 2.4 seconds here (22 MB).
- **Why a commit.** The registry's sets (`--config p/python`) are whatever is served that day: the same change
  could pass on Monday and fail on Tuesday, and a ship and its CI run could disagree. A new commit is a new set
  of rules, and a ticket's to try.
- **What runs.** `semgrep scan` on the files the change adds or edits, with the rules of the language's folder
  (TypeScript reads `typescript` and `javascript`), and with `--metrics=off`, `--disable-version-check` and
  `--disable-nosem`: no usage data leaves the machine, and a `nosemgrep` comment hides nothing. A finding
  reads `path:line: RULE: the rule's message`.
- **Off.** `sensors_off = ["*-semgrep"]`, first in `.rail/config.toml`. A project that analyses other people's
  code as a service is not covered by the rules' licence, and switches it off or brings its own rules.
- **Your own rules.** `RAIL_SEMGREP_RULES` names a folder to read in place of the fetched one, with one folder
  of rules for each language (`python/`, `go/`). Nothing is fetched then.
- **Time.** Semgrep takes seconds to load a folder of rules before it reads a file: one changed Python file took
  9.4 seconds on an idle 4-CPU machine with the 337 rule files of `python`, and 12.6 on a busy one. `rail work`
  and the ship each run it. A change that touches no file of the language does not start it.

## A project that has code already

The sensors read the lines a change adds, and the ones that compare read what a change causes. So on the day
Rail is set up, a project's old code fails nothing, and it stays as loose as it was until a ticket writes
there: a ticket answers for its own lines in an old file, never for the file.

A project that wants its whole tree to hold what the sensors ask does that once, by hand. Rail builds nothing
for it, since only the project knows which findings to mend, which to leave, and in how many changes. These are
the sensors' own commands over the whole tree. Run them in a project's folder, with the tools Rail installed
on `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
E="$(git rev-parse --show-toplevel)/.rail/engine"
```

Python, after the project's `setup`:

```bash
python3 "$E/sensors/ruff_check.py" --fix $(git ls-files '*.py' '*.pyi')   # ruff's safe fixes
uv run ruff format --extend-exclude .rail --extend-exclude .claude .      # the project's formatter
python3 "$E/sensors/ruff_check.py"                                        # python-lint: what is left
python3 "$E/sensors/basedpyright_check.py"                                # python-types
python3 "$E/sensors/dead_python.py"                                       # python-dead
```

TypeScript, after the project's `setup`:

```bash
FILES=$(git ls-files '*.ts' '*.tsx' '*.mts' '*.cts' '*.js' '*.jsx' '*.mjs' '*.cjs')
python3 "$E/sensors/oxlint.py" --fix $FILES                               # oxlint's safe fixes
oxfmt --no-error-on-unmatched-pattern $FILES
python3 "$E/sensors/oxlint.py"                                            # typescript-lint: what is left
python3 "$E/sensors/tsc.py"                                               # typescript-types
fallow dead-code -c "$E/sensors/fallow.json" --format compact --quiet     # typescript-deps, over the whole tree
```

Go:

```bash
golangci-lint run --fix --issues-exit-code 0 -c "$E/sensors/golangci-fix.yml" ./...   # six linters' fixes
golangci-lint fmt --no-config -E gofumpt ./...
golangci-lint run -c "$E/sensors/golangci.yml" ./...                      # go-lint: what is left
deadcode -test ./...                                                      # go-dead
```

Rust, in each package's folder (`-p NAME` names a member of a workspace):

```bash
python3 "$E/sensors/cargo-clippy.py" --fix -p NAME                        # clippy's machine-applicable fixes
cargo fmt -p NAME
python3 "$E/sensors/cargo-clippy.py"                                      # rust-lint: what is left
```

- **What is left is mended by hand**, with no suppression comment: the sensors take no notice of one, and the
  profile's rule refuses a new one. Rail's own four sample projects were brought to no findings this way: the
  fix commands changed one file in the Go sample and none in the others, and 13 findings of `python-types`,
  5 of `go-lint`, 2 in the TypeScript sample and 1 of `rust-lint` were mended by hand.
- **The dead-code commands list everything**, old and new. `python-dead` and `go-dead` fail a ticket only for
  what its change leaves dead, so the list is for reading, not a debt to clear.
- **Semgrep reads only changed files** as a sensor. Over a tree:
  `semgrep scan --metrics=off --disable-version-check --config "$HOME/.local/share/rail/semgrep-rules/COMMIT/python" .`,
  with the commit `.rail/engine/tools.toml` names.
- **The fix commands touch many files.** Ship them as a ticket of their own: a change that holds only what the
  tools wrote is read fast, and the mends by hand come after it, in tickets of a size a reviewer can check.
  Run the project's own `verify` before each ship, as for any change.
- **`fallow dead-code` and `fallow audit`.** The sensor runs `fallow audit`, which reports only what a change
  introduces; `fallow dead-code` with the same settings is the whole tree.

## A project's own sensor

```toml
[[sensors]]
id = "words"
paths = ["src/**"]                 # runs only when the change touches these; every change when left out
command = 'python3 "$RAIL_SENSORS/find.py" src'
ok_exit = [0]                      # no violations; [0] when left out
violations_exit = [1]              # violations printed; [1] when left out
tests = true                       # false: a violation in a test file fails nothing; true when left out
compare = "base"                   # what the change causes counts on any line (below); left out: added lines only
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
In 30 model runs no worker ran it (`rail docs guides`), so `rail work` runs the ship's checks itself after
its worker stops, the sensors among them, and the same worker goes on with what they find, as no attempt
(`[worker] mend_rounds`, `rail docs loop`). In a model run of that, five changes failed `sensors` there and
each was mended in the worker's next run, with no `SENSOR(NN)` comment.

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

**A sensor that compares.** Some findings are not on a line the change adds: a change that removes the last
call of a function leaves it dead on a line the change never touched. A sensor with `compare` counts a finding
wherever its line is. With `compare = "base"` the command runs twice, on the change and on the base the change
started from, and what fails is each finding the base lacks: the same file and the same message, whatever the
line number. The base is read in a checkout of its own where no `setup` ran, so the command must work on
source text alone, and its findings are kept for the base's commit, so the checks of `rail work` and the ship
after them read the base once. With `compare = "tool"` the tool made the comparison itself, as one that takes
`$RAIL_BASE` does, and every finding it prints counts. A file that is renamed has its old findings counted as
new. A `SENSOR(NN)` comment answers a finding of such a sensor as it answers any other.

**Exit codes.** An exit in `ok_exit` passes. An exit in `violations_exit` has its output read; when no line of it has the form `path:line: message`, nothing was checked and the step could not run, since many tools exit 1 for a setting they do not know as they do for findings. Any other exit
is `could_not_run`: nothing was checked, and it counts as an attempt. The brief then tells two cases apart.
For exit 127 or 126 the tool is missing, and the brief says to install it. For any other exit the tool
crashed, or its command or config is wrong, and the brief says so: a change that broke what the tool reads is
the agent's to fix, and the sensor itself is a person's. `rail doctor` lists each sensor whose tool is not on
the machine, before a ship finds out.

**Choosing a sensor.** A good one is fast, reads source text without a build, and reports a kind of mistake
that agents make and reviewers tire of: a second copy of code that exists, a function that grew past what one
reader holds. What must hold for the whole program belongs in `verify`; a sensor is for what should stop
getting worse.
