"""Semgrep with Semgrep's own rules, on the files a change touches (rail docs sensors).

    python3 "$RAIL_ENGINE/sensors/semgrep_scan.py" python          # the folders of rules to read, by name

The rules are not Rail's and are in no repository: Rail's list of tools names their repository and one commit of it,
and a machine fetches that when it is set up (rail docs languages). Without them there is nothing to check with,
and the sensor says so as a tool that is missing. Only the files the change adds or edits are read: a rule looks
at one file at a time, and only a finding on a line the change adds counts, so the rest of the tree would be
read for nothing. Semgrep is told to send no usage data, to look for no newer version, and to take no notice of a
`nosemgrep` comment. It prints `path:line: rule: message` and exits 1 when there is a finding.
"""

import json
import os
import subprocess
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

NAME = "semgrep-rules"
FILES = 400  # the files one run of semgrep is given: a command line has a longest length
# The files a folder's rules read. Semgrep takes many seconds to load a folder of rules before it looks at a file,
# so a change with no such file does not start it.
READS = {"python": (".py", ".pyi"), "typescript": (".ts", ".tsx", ".mts", ".cts"),
         "javascript": (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts"), "go": (".go",),
         "rust": (".rs",)}


def rules():
    """The folder the rules are in: the one the list's `env` variable names, or the fetched one (toolbox.folder)."""
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools.toml"), "rb") as f:
        entry = tomllib.load(f)[NAME]
    named = os.environ.get(entry.get("env") or "")
    if named:
        return named
    tools = os.environ.get("RAIL_TOOLS_DIR") or os.path.join(os.path.expanduser("~"), ".local")
    folder = os.path.join(tools, "share", "rail", NAME, entry["commit"])
    return folder if os.path.isfile(os.path.join(folder, ".rail-fetched")) else None


def main(folders):
    root = rules()
    if root is None:
        print("Semgrep's rules are not on this machine. `rail provision` fetches them, as does the next claim or"
              " ship; the machine must reach the rules' repository once.", file=sys.stderr)
        return 127  # a tool that is missing: nothing was checked, and the brief says to install it
    configs = [os.path.join(root, name) for name in folders if os.path.isdir(os.path.join(root, name))]
    ends = tuple(end for name in folders for end in READS.get(name, ()))
    files = [name for name in common.changed(common.base()) if not ends or name.endswith(ends)]
    if not configs or not files:
        return 0
    env = dict(os.environ, SEMGREP_SEND_METRICS="off", SEMGREP_ENABLE_VERSION_CHECK="0")
    found = 0
    for at in range(0, len(files), FILES):
        command = ["semgrep", "scan", "--metrics=off", "--disable-version-check", "--disable-nosem", "--json",
                   "--quiet", "--no-git-ignore", *[x for config in configs for x in ("--config", config)],
                   *files[at:at + FILES]]
        done = subprocess.run(command, capture_output=True, text=True, errors="replace", env=env)
        try:
            results = json.loads(done.stdout)["results"]
        except (ValueError, KeyError):
            results = None
        if results is None or done.returncode not in (0, 1):
            print(done.stderr[-2000:] or done.stdout[-2000:], file=sys.stderr)
            return done.returncode if done.returncode not in (0, 1) else 2
        for result in results:
            # A rule's id is the path of its file, dots for slashes: what comes before the folder's name is where
            # this machine keeps the rules, which nobody needs to read.
            rule = result["check_id"]
            for name in folders:
                if f".{name}." in f".{rule}":
                    rule = name + "." + f".{rule}".split(f".{name}.", 1)[1]
                    break
            message = " ".join(result["extra"]["message"].split())
            start, end = result["start"]["line"], result["end"]["line"]
            where = f"{start}-{end}" if end > start else f"{start}"
            print(f"{result['path']}:{where}: {rule}: {message}")
            found += 1
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
