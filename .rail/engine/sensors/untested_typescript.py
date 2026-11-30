#!/usr/bin/env python3
"""Rail's typescript-untested sensor (rail docs sensors): the lines of the TypeScript and JavaScript files a change
touches that the project's tests did not run. The tests run once, through the project's own `test` script and the
manager the profile's `tests` part uses, with coverage on:

- vitest (the script's last command): its own coverage, `--coverage.enabled` with the lcov reporter. It needs the
  provider among the project's dependencies (@vitest/coverage-v8 or @vitest/coverage-istanbul); with none the
  sensor could not run.
- jest and `bun test`: their own coverage, which they bring, with the lcov reporter.
- any other runner whose code runs as files in Node processes (`node --test`, mocha, tsx): NODE_V8_COVERAGE, which
  every Node process honours and writes on exit. Its block ranges are read here. A file Node ran with its types
  stripped keeps every offset, so the ranges fall on the file as written; a file Node or a loader transformed is
  read through the source map Node keeps beside the ranges. A line counts as code only where something is left on
  it once types and comments are gone, so a `type`, an `interface`, an `import type`, a comment or a lone closing
  brace is never reported.

A changed file with code that no test loads is reported at its first line. Exit 0 with no finding, 1 with some, 2
when the tests fail under coverage or the report can't be read, 127 when the coverage tool is missing.

usage: untested_typescript.py
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import untested  # noqa: E402

PROFILE = os.path.join(os.path.dirname(HERE), "profiles", "typescript", "profile.toml")
ENDS = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
TYPED = (".ts", ".mts", ".cts")
# Tool settings a test never loads: vite.config.ts, eslint.config.mjs, tsup.config.ts and the like.
SETTINGS = re.compile(r"(^|/)[^/]+\.config\.[cm]?[jt]sx?$|\.d\.[cm]?ts$")
CLOSERS = set("})];,")
SHOWN = 4000  # characters of a failing test run's output that are shown


def profile():
    with open(PROFILE, "rb") as f:
        return tomllib.load(f)


def glob_re(pattern):
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def members():
    """The folders, relative to here, that a pnpm-workspace.yaml git tracks here or above names as its members: as
    the engine reads them, each is a project of its own (rail docs languages). A package.json below this folder that
    no workspace names belongs to this project."""
    here, root = os.path.realpath("."), top()
    folder = here
    while True:
        path = os.path.join(folder, "pnpm-workspace.yaml")
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", path], capture_output=True).returncode == 0
        if os.path.isfile(path) and tracked:
            with open(path, encoding="utf-8", errors="replace") as f:
                globs = packages(f.read())
            keep = [glob_re(g) for g in globs if not g.startswith("!")]
            drop = [glob_re(g[1:]) for g in globs if g.startswith("!")]
            found = set()
            for dirpath, dirnames, filenames in os.walk(here):
                dirnames[:] = [d for d in dirnames if d != "node_modules" and not d.startswith(".")]
                rel = os.path.relpath(dirpath, folder).replace(os.sep, "/")
                if dirpath != here and "package.json" in filenames and any(g.match(rel) for g in keep) \
                        and not any(g.match(rel) for g in drop):
                    found.add(os.path.relpath(dirpath, here).replace(os.sep, "/"))
            return found
        if folder == root or os.path.dirname(folder) == folder:
            return set()
        folder = os.path.dirname(folder)


def packages(text):
    """The `packages` list of a pnpm-workspace.yaml, as block (`- item`) or inline (`[a, b]`) lines."""
    items, inside = [], False
    for line in text.splitlines():
        bare = line.split(" #")[0].rstrip()
        if not bare.strip():
            continue
        if not line[:1].isspace() and not bare.startswith("-"):
            key, _, rest = bare.partition(":")
            inside = key.strip() == "packages"
            if inside and rest.strip().startswith("["):
                items += [i.strip().strip("'\"") for i in rest.strip().strip("[]").split(",") if i.strip()]
        elif inside and bare.strip().startswith("- "):
            items.append(bare.strip()[2:].strip().strip("'\""))
    return [i.rstrip("/") for i in items]


def sources(tests):
    """The changed files of the language in this project, not in a workspace member below it, that are no test, no
    declaration file and no tool's settings. A member's own run of the sensor reads its files with its tests."""
    globs, others = [glob_re(g) for g in tests], members()
    return [path for path in untested.changed(ENDS)
            if not SETTINGS.search(path) and not any(g.match(path) for g in globs)
            and not any(path.startswith(folder + "/") for folder in others)]


def top():
    found = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return os.path.realpath(found.stdout.strip()) if found.returncode == 0 else os.path.realpath(".")


def manager(managers):
    """The profile's manager of this project: the first whose lockfile is here or in a folder above, up to the
    repository's root (a workspace's root holds it for its members); with none, the first."""
    here, root = os.path.realpath("."), top()
    while True:
        for m in managers:
            if os.path.isfile(os.path.join(here, m["lockfile"])):
                return m
        if here == root or os.path.dirname(here) == here:
            return managers[0]
        here = os.path.dirname(here)


def test_command(m):
    return next(part["run"] for part in m["verify"] if part["part"] == "tests")


def with_args(m, command, args):
    """The test command with arguments for the script's last command: npm passes them on only after `--`."""
    quoted = " ".join(shlex.quote(a) for a in args)
    return f"{command} -- {quoted}" if m["name"] == "npm" else f"{command} {quoted}"


RUNNERS = {"vitest": r"(^|[\s/])vitest(\s|$)", "jest": r"(^|[\s/])jest(\s|$)", "bun": r"(^|\s)bun\s+test(\s|$)"}


def runner(script):
    """'vitest', 'jest' or 'bun' when the test script's last command is that runner, else 'node'."""
    last = re.split(r"&&|\|\||;|\|", script)[-1]
    for name, pattern in RUNNERS.items():
        if re.search(pattern, last):
            return name
    for name, pattern in RUNNERS.items():
        if re.search(pattern, script):
            return f"{name}-not-last"
    return "node"


def installed(package):
    """The folder of a package in a node_modules here or in a folder above, up to the repository's root."""
    here, root = os.path.realpath("."), top()
    while True:
        path = os.path.join(here, "node_modules", package)
        if os.path.isdir(path):
            return path
        if here == root or os.path.dirname(here) == here:
            return None
        here = os.path.dirname(here)


def run_tests(command, env):
    done = subprocess.run(command, shell=True, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors="replace")
    if done.returncode != 0:
        print(f"The tests failed under coverage (`{command}` exited {done.returncode}), so nothing was measured:\n"
              f"{done.stdout[-SHOWN:]}", file=sys.stderr)
        return False
    return True


# ---- what a line holds once types and comments are gone

REGEX_AFTER = set("(,=:[!&|?{};+-*%<>~^")
REGEX_WORDS = {"return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw", "yield",
               "await", "instanceof"}


def code_mask(text):
    """For each character of JavaScript text, True where it is code: not in a comment, not blank. Strings and
    template literals are code; a regular expression is told from a division by what comes before it."""
    mask, i, n = [False] * len(text), 0, len(text)
    braces = []          # for each open `${`, the depth of `{` it opened at
    depth, last = 0, ""  # last: the last code token's final character, or a word

    def template(i):
        """Scan a template literal's text from i; returns where code resumes and whether it ended."""
        while i < n:
            c = text[i]
            if c == "\\":
                mask[i:i + 2] = [True] * len(mask[i:i + 2])
                i += 2
                continue
            mask[i] = not c.isspace()
            if c == "`":
                return i + 1, True
            if c == "$" and i + 1 < n and text[i + 1] == "{":
                mask[i + 1] = True
                return i + 2, False
            i += 1
        return i, True

    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
        elif text.startswith("//", i):
            end = text.find("\n", i)
            i = n if end < 0 else end
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = n if end < 0 else end + 2
        elif c in "'\"":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            for k in range(i, min(j + 1, n)):
                mask[k] = not text[k].isspace()
            i, last = j + 1, "a"
        elif c == "`":
            mask[i] = True
            i, ended = template(i + 1)
            if not ended:
                braces.append(depth)
                depth += 1
            last = "a"
        elif c == "/" and (last == "" or last in REGEX_AFTER or last in REGEX_WORDS):
            j, klass = i + 1, False
            while j < n and text[j] != "\n":
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == "[":
                    klass = True
                elif text[j] == "]":
                    klass = False
                elif text[j] == "/" and not klass:
                    break
                j += 1
            j += 1
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            for k in range(i, min(j, n)):
                mask[k] = not text[k].isspace()
            i, last = j, "a"
        elif c.isalnum() or c in "_$":
            j = i
            while j < n and (text[j].isalnum() or text[j] in "_$"):
                j += 1
            mask[i:j] = [True] * (j - i)
            last, i = text[i:j], j
        else:
            mask[i] = True
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if braces and braces[-1] == depth:
                    braces.pop()
                    i, ended = template(i + 1)
                    if not ended:
                        braces.append(depth)
                        depth += 1
                    last = "a"
                    continue
            last = c if c not in ")]" else "a"
            i += 1
    return mask


def code_lines(text):
    """{line number: [character indexes of its code]} for each line with code on it that is more than closing
    brackets: a lone `}` is where a block ends, not something a test runs."""
    mask, found, line, start = code_mask(text), {}, 1, 0
    for i, c in enumerate(text + "\n"):
        if c == "\n":
            kept = [k for k in range(start, i) if mask[k]]
            if any(text[k] not in CLOSERS for k in kept):
                found[line] = kept
            line, start = line + 1, i + 1
    return found


STRIP = """
const fs = require("node:fs"), m = require("node:module"), out = {};
for (const path of process.argv.slice(1)) {
  try { out[path] = m.stripTypeScriptTypes(fs.readFileSync(path, "utf8"), { mode: "strip" }); }
  catch { out[path] = null; }
}
process.stdout.write(JSON.stringify(out));
"""


def stripped(files):
    """{path: the text as Node runs it with its types stripped, offsets kept}: JavaScript as it is, and None for
    a file Node can't strip (an enum, JSX), which runs only transformed. Node's own stripper, so a type is read
    as Node reads it."""
    texts, typed = {}, [p for p in files if p.endswith(TYPED)]
    for path in files:
        if path not in typed:
            with open(path, encoding="utf-8", errors="replace") as f:
                texts[path] = None if path.endswith((".tsx", ".jsx")) else f.read()
    if typed:
        done = subprocess.run(["node", "--no-warnings", "-e", STRIP, *typed], capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(f"node could not strip the types of the changed files: {done.stderr.strip()[-500:]}")
        texts.update(json.loads(done.stdout))
    return texts


# ---- NODE_V8_COVERAGE

def counts(functions, size):
    """The count V8 gives each UTF-16 unit of a script: the innermost range that holds it wins."""
    ranges = sorted((r["startOffset"], -r["endOffset"], r["count"]) for f in functions for r in f["ranges"])
    painted = [0] * size
    for start, end, count in ranges:
        end = min(-end, size)
        if start < end:
            painted[start:end] = [count] * (end - start)
    return painted


def units(text):
    """The UTF-16 offset of each character, as V8 counts them."""
    offsets, at = [], 0
    for c in text:
        offsets.append(at)
        at += 2 if ord(c) > 0xFFFF else 1
    return offsets, at


B64 = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")}


def segments(mappings):
    """Each generated line's segments of a source map, as (column, source, original line), 0-based."""
    lines, source, orig = [], 0, 0
    for row in mappings.split(";"):
        found, column = [], 0
        for seg in filter(None, row.split(",")):
            values, value, shift = [], 0, 0
            for c in seg:
                digit = B64[c]
                value += (digit & 31) << shift
                if digit & 32:
                    shift += 5
                else:
                    values.append(-(value >> 1) if value & 1 else value >> 1)
                    value, shift = 0, 0
            column += values[0]
            if len(values) >= 4:
                source += values[1]
                orig += values[2]
                found.append((column, source, orig))
        lines.append(found)
    return lines


def mapped(url, functions, cached, here):
    """{path: {line: hits}} for a script Node ran transformed, through its source map: an original line is listed
    when generated code maps to it, and run when any of that code ran."""
    data, lengths = cached["data"], cached["lineLengths"]
    painted = counts(functions, sum(lengths) + len(lengths))
    root = data.get("sourceRoot") or ""
    names = []
    for source in data.get("sources") or []:
        full = urllib.parse.urljoin(url, root + source) if root or not source.startswith("file:") else source
        path = urllib.request.url2pathname(urllib.parse.urlparse(full).path) if full.startswith("file:") else None
        names.append(os.path.relpath(os.path.realpath(path), here) if path else None)
    found, at = {}, 0
    for row, length in zip(segments(data["mappings"]), lengths):
        for k, (column, source, orig) in enumerate(row):
            name = names[source] if source < len(names) else None
            if name is None:
                continue
            end = row[k + 1][0] if k + 1 < len(row) else length
            span = painted[at + column:at + max(end, column + 1)]
            lines = found.setdefault(name, {})
            lines[orig + 1] = max(lines.get(orig + 1, 0), max(span, default=0))
        at += length + 1
    return found


def v8(command, env, files, texts):
    """{path: {line: hits}} for `files` from a run of the tests with NODE_V8_COVERAGE."""
    here = os.path.realpath(".")
    with tempfile.TemporaryDirectory(prefix="rail-v8-") as folder:
        if not run_tests(command, dict(env, NODE_V8_COVERAGE=folder)):
            return None
        reports = []
        for name in sorted(os.listdir(folder)):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                reports.append(json.load(f))
    wanted = {os.path.realpath(p): p for p in files}
    hits, ours, lines_of = {}, False, {}
    for report in reports:
        cache = report.get("source-map-cache") or {}
        for script in report.get("result") or []:
            url = script.get("url") or ""
            if not url.startswith("file:"):
                continue
            path = os.path.realpath(urllib.request.url2pathname(urllib.parse.urlparse(url).path))
            if not path.startswith(here + os.sep) or "/node_modules/" in path:
                continue
            ours = True
            if url in cache:
                for name, lines in mapped(url, script["functions"], cache[url], here).items():
                    if name in files:
                        merged = hits.setdefault(name, {})
                        for n, h in lines.items():
                            merged[n] = max(merged.get(n, 0), h)
                continue
            name = wanted.get(path)
            if name is None:
                continue
            text = texts.get(name)
            if text is None:
                raise RuntimeError(f"Node ran {name} transformed and kept no source map of it, so its ranges can't be"
                                   " placed on its lines")
            offsets, size = units(text)
            top_range = script["functions"][0]["ranges"][0] if script["functions"] else {"endOffset": size}
            # Node's stripper ends the text it runs with a line that names the file; the offsets before it hold.
            if top_range["endOffset"] not in (size, size + len(f"\n\n//# sourceURL={url}")):
                raise RuntimeError(f"Node ran {name} as {top_range['endOffset']} characters, not the {size} it holds,"
                                   " and kept no source map of it, so its ranges can't be placed on its lines")
            painted = counts(script["functions"], size)
            if name not in lines_of:
                lines_of[name] = code_lines(text)
            merged = hits.setdefault(name, {})
            for n, kept in lines_of[name].items():
                merged[n] = max(merged.get(n, 0), max(painted[offsets[k]] for k in kept))
    if not ours:
        print(f"`{command}` ran no file of the project in a Node process that wrote coverage: the tests run in"
              " another runtime (deno), or a runner this sensor does not read.", file=sys.stderr)
        return None
    return hits


# ---- a runner's own coverage

def lcov_run(m, command, env, script, name, folder):
    """{path: {line: hits}} from the runner's lcov report, or None when the run failed. Ends the sensor with 127
    when vitest has no coverage provider."""
    if name == "vitest":
        if not (installed("@vitest/coverage-v8") or installed("@vitest/coverage-istanbul")):
            print("vitest runs this project's tests, and measuring them needs its coverage provider among the"
                  " project's dev dependencies: add @vitest/coverage-v8 at the version of vitest.", file=sys.stderr)
            raise SystemExit(127)
        args = ["--coverage.enabled=true", "--coverage.reporter=lcov", f"--coverage.reportsDirectory={folder}",
                "--coverage.clean=true", *[f"--coverage.thresholds.{k}=0"
                                           for k in ("lines", "functions", "branches", "statements")]]
    elif name == "jest":
        args = ["--coverage", "--coverageReporters=lcov", f"--coverageDirectory={folder}", "--coverageThreshold={}"]
    else:
        args = ["--coverage", "--coverage-reporter=lcov", f"--coverage-dir={folder}"]
    if not run_tests(with_args(m, command, args), env):
        return None
    try:
        with open(os.path.join(folder, "lcov.info"), encoding="utf-8") as f:
            hits = untested.lcov(f.read(), ".")
    except OSError as e:
        print(f"{name} wrote no lcov report ({e}): the test script `{script}` may not pass the coverage flags on.",
              file=sys.stderr)
        return None
    # A report whose paths start from another folder names no file here, and every changed file would read as
    # loaded by no test.
    if not any(os.path.isfile(path) and not path.startswith("..") for path in hits):
        print(f"{name}'s lcov report names no file of this folder: {', '.join(sorted(hits)[:5]) or 'none'}.",
              file=sys.stderr)
        return None
    return hits


def main():
    data = profile()
    files = sources(data["tests"])
    if not files:
        return 0
    try:
        with open("package.json", encoding="utf-8") as f:
            script = (json.load(f).get("scripts") or {}).get("test")
    except (OSError, ValueError) as e:
        print(f"package.json could not be read: {e}", file=sys.stderr)
        return 2
    if not script:
        print("package.json has no `test` script, so there are no tests to measure.", file=sys.stderr)
        return 2
    if not shutil.which("node"):
        print("no node on PATH", file=sys.stderr)
        return 127
    m = manager(data["managers"])
    command, env = test_command(m), dict(os.environ)
    name = runner(script)
    if name.endswith("-not-last"):
        print(f"The test script `{script}` runs {name.split('-')[0]}, but not as its last command, so the coverage"
              " flags can't reach it.", file=sys.stderr)
        return 2
    try:
        texts = stripped(files)
        if name == "node":
            hits = v8(command, env, files, texts)
        else:
            with tempfile.TemporaryDirectory(prefix="rail-lcov-") as folder:
                hits = lcov_run(m, command, env, script, name, folder)
    except (RuntimeError, ValueError, KeyError, OSError) as e:
        print(f"The coverage could not be read: {e}", file=sys.stderr)
        return 2
    if hits is None:
        return 2
    # A tool or a source map lists a closing brace or a comment where it put code out for it: such a line is no
    # line a test runs.
    for path in files:
        if path in hits:
            with open(path, encoding="utf-8", errors="replace") as f:
                written = code_lines(f.read())
            hits[path] = {n: h for n, h in hits[path].items() if n in written}
    # A file with nothing left to run once its types are gone (types only) is loaded by no test, and rightly.
    measured = [p for p in files if texts.get(p) is None or code_lines(texts[p])]
    return untested.report(hits, measured, measured)


if __name__ == "__main__":
    sys.exit(main())
