"""Print statement and branch coverage for one function from a coverage JSON report.

    python tools/function_coverage.py report.json create_refund_request
"""
import json
import sys

report, name = sys.argv[1], sys.argv[2]
with open(report) as f:
    function = json.load(f)["files"]["database.py"]["functions"][name]
s = function["summary"]
for label, hit, total in [("Statements", s["covered_lines"], s["num_statements"]),
                          ("Branches", s["covered_branches"], s["num_branches"])]:
    print(f"{label}: {hit}/{total} ({100 * hit / total:.0f}%)")
print("Missing lines:", function["missing_lines"])
print("Missing branches:", [f"{a}->{b}" for a, b in function.get("missing_branches", [])])
