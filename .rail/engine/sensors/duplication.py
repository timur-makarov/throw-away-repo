#!/usr/bin/env python3
"""Rail's duplication sensor (rail docs sensors): code this change adds that stands somewhere else too. One
violation a line, `path:start-end: message`, and exit 1 with any.

jscpd compares every source file of the tree, so a copy of code that was there before is found. Each pair it finds
is printed once for each side that the change wrote: more than half of the side's lines are lines the change
adds. Two old copies fail nothing, nor does a line edited inside one of them, and the engine drops code that was
only moved.

usage: duplication.py [--min-tokens N] [--min-lines N]
"""

import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

MIN_TOKENS, MIN_LINES = 50, 10
# Source code only: a second copy of a config block, a table of data or a page of text is no finding.
FORMATS = ("python,javascript,jsx,typescript,tsx,rust,go,java,kotlin,c,cpp,csharp,ruby,php,swift,scala,lua,dart,"
           "elixir,bash")


def option(argv, name, default):
    return argv[argv.index(name) + 1] if name in argv else str(default)


def main(argv):
    touched = set(common.changed(common.base()))
    if not touched:
        return 0
    with tempfile.TemporaryDirectory(prefix="rail-duplication-") as tmp:
        ran = subprocess.run(
            ["jscpd", "--min-tokens", option(argv, "--min-tokens", MIN_TOKENS),
             "--min-lines", option(argv, "--min-lines", MIN_LINES), "--format", FORMATS,
             "--ignore", ",".join(f"**/{part}**" for part in common.SKIP),
             "--reporters", "json", "--output", tmp, "--silent", "--no-tips", "."],
            capture_output=True, text=True, errors="replace")
        report = os.path.join(tmp, "jscpd-report.json")
        if ran.returncode != 0 or not os.path.exists(report):
            sys.stderr.write(ran.stdout + ran.stderr)
            return 127 if ran.returncode == 127 else 2
        with open(report, encoding="utf-8") as f:
            pairs = json.load(f).get("duplicates") or []
    failed, start, new = 0, common.base(), {}
    for pair in pairs:
        sides = [pair["firstFile"], pair["secondFile"]]
        for mine, other in (sides, sides[::-1]):
            path = os.path.normpath(mine["name"])
            if path not in touched:
                continue
            # A copy is new when most of its lines are: a line edited inside one of two old copies adds no copy.
            if path not in new:
                new[path] = common.added(start, path)
            lines = range(mine["start"], mine["end"] + 1)
            if new[path] is not None and 2 * sum(n in new[path] for n in lines) <= len(lines):
                continue
            print(f"{path}:{mine['start']}-{mine['end']}: these {pair.get('lines') or mine['end'] - mine['start'] + 1}"
                  f" lines are also at {os.path.normpath(other['name'])}:{other['start']}-{other['end']}")
            failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
