"""Fail when Ruff or Bandit report a problem that was not there before.

    python tools/static_gate.py            # check (used by CI)
    python tools/static_gate.py --accept   # record the current findings as accepted

Checked: Ruff error rules (E9 syntax, F pyflakes) and Bandit medium and high severity.
Accepted findings are listed in tools/static_accepted.txt and printed on every run.
"""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ACCEPTED = Path("tools/static_accepted.txt")


def run(*command):
    result = subprocess.run([sys.executable, "-m", *command], capture_output=True, text=True)
    if result.returncode not in (0, 1):  # 1 only means "findings"
        sys.exit(f"{command[0]} could not run:\n{result.stderr}")
    return json.loads(result.stdout)


def relative(filename):
    return Path(filename).resolve().relative_to(Path.cwd()).as_posix()


# No line numbers, so that moving code around does not make an old finding "new".
# Ruff's message names the symbol; Bandit's is generic, so the source line is used.
findings = [f"ruff {f['code']} {relative(f['filename'])}: {f['message']}"
            for f in run("ruff", "check", "--select", "E9,F", "--output-format", "json",
                         "app.py", "database.py", "tests", "tools")]
for f in run("bandit", "-q", "-ll", "-f", "json", "app.py", "database.py")["results"]:
    path = relative(f["filename"])
    source = Path(path).read_text(encoding="utf-8").splitlines()[f["line_number"] - 1]
    findings.append(f"bandit {f['test_id']} {path}: {source.strip()}")

if "--accept" in sys.argv:
    ACCEPTED.write_text("".join(f"{f}\n" for f in sorted(findings)), encoding="utf-8")
    sys.exit(print(f"Accepted {len(findings)} findings."))

accepted = Counter(ACCEPTED.read_text(encoding="utf-8").splitlines())
new = Counter(findings) - accepted
for finding in sorted((Counter(findings) - new).elements()):
    print("accepted:", finding)
for finding in sorted(new.elements()):
    print("NEW:     ", finding)
print(f"{len(findings)} findings, {sum(new.values())} new")
sys.exit(1 if new else 0)
