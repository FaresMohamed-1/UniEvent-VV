"""Copy test results into the test case sheet and the traceability matrix.

    python -m pytest --junitxml=evidence/baseline/results.xml
    python tools/record_results.py evidence/baseline/results.xml
"""
import csv
import sys
import xml.etree.ElementTree as ET

# These pass only because the feature they guard does not work at all (see SR-05).
INCONCLUSIVE = {
    "TC-AU-11": "Passed, but every password change is refused (SR-05)",
    "TC-AU-12": "Passed, but every password change is refused (SR-05)",
}

outcomes = {}
for test in ET.parse(sys.argv[1]).iter("testcase"):
    for prop in test.iter("property"):
        if prop.get("name") == "case":
            problem = test.find("failure")
            if problem is None:
                problem = test.find("error")
            reasons = outcomes.setdefault(prop.get("value"), [])
            if problem is not None:
                reason = problem.get("message").splitlines()[0]
                reasons.append(reason.removeprefix("AssertionError: "))

with open("docs/test-cases.csv", newline="", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))

unknown = set(outcomes) - {c["ID"] for c in cases}
assert not unknown, f"Tests cite cases that are not in the sheet: {unknown}"

for case in cases:
    reasons = outcomes.get(case["ID"])
    if reasons is None:
        case["Actual result"], case["Status"] = "", "Not run"
    elif reasons:
        case["Actual result"], case["Status"] = " | ".join(dict.fromkeys(reasons)), "Fail"
    elif case["ID"] in INCONCLUSIVE:
        case["Actual result"], case["Status"] = INCONCLUSIVE[case["ID"]], "Inconclusive"
    else:
        case["Actual result"], case["Status"] = "As expected", "Pass"

with open("docs/test-cases.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(cases[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(cases)

status = {c["ID"]: c["Status"] for c in cases}
by_requirement = {}
for case in cases:
    for requirement in case["Requirement"].split("; "):
        by_requirement.setdefault(requirement, []).append(case["ID"])


def key(requirement):
    return [int(part) for part in requirement[2:].split(".")]


def summary(ids):
    results = [status[i] for i in ids]
    return ", ".join(f"{results.count(s)} {s.lower()}"
                     for s in ["Pass", "Fail", "Inconclusive", "Not run"] if s in results)


defects = {}
with open("docs/defects.csv", newline="", encoding="utf-8") as f:
    for defect in csv.DictReader(f):
        for requirement in defect["Requirement ID"].split("; "):
            defects.setdefault(requirement, []).append(defect["Bug Report ID"])

lines = ["# Traceability matrix", "",
         "Requirement to test to result to defect. See [defects.csv](defects.csv).",
         "", "| Requirement | Test cases | Results | Defects |", "|---|---|---|---|"]
lines += [f"| {r} | {', '.join(by_requirement[r])} | {summary(by_requirement[r])} | {', '.join(defects.get(r, []))} |"
          for r in sorted(by_requirement, key=key)]
with open("docs/traceability.md", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")

totals = {}
for case in cases:
    totals.setdefault(case["Level"], {}).setdefault(case["Status"], 0)
    totals[case["Level"]][case["Status"]] += 1
print(len(cases), "cases;", len(by_requirement), "requirements")
for level, counts in totals.items():
    print(level, counts)
