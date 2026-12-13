"""Summarise the raw results as tables (printed) and a chart (chart.svg)."""
import csv
from pathlib import Path
from statistics import median

RESULTS = Path(__file__).resolve().parent.parent / "evidence" / "performance"
LEVELS, RUNS, LIMIT = (1, 10, 30), (1, 2, 3), 500


def stats(users, run):
    with open(RESULTS / f"u{users:02d}-run{run}_stats.csv", newline="") as f:
        return {row["Name"]: row for row in csv.DictReader(f)}


def tables():
    print("| Users | Run | Requests | Errors | Error rate | Throughput (req/s) | p95 (ms) |")
    print("|---|---|---|---|---|---|---|")
    for users in LEVELS:
        for run in RUNS:
            row = stats(users, run)["Aggregated"]
            count, failed = int(row["Request Count"]), int(row["Failure Count"])
            print(f"| {users} | {run} | {count} | {failed} | {100 * failed / count:.1f}% "
                  f"| {float(row['Requests/s']):.2f} | {row['95%']} |")
    print("\n| Request | p95 at 1 user | p95 at 10 users | p95 at 30 users |")
    print("|---|---|---|---|")
    for name in [n for n in stats(30, 1) if n != "Aggregated"]:
        cells = [median(int(stats(u, r)[name]["95%"]) for r in RUNS if name in stats(u, r))
                 for u in LEVELS]
        print(f"| {name} | " + " | ".join(f"{c} ms" for c in cells) + " |")


def chart():
    values = {u: [int(stats(u, r)["Aggregated"]["95%"]) for r in RUNS] for u in LEVELS}
    top, left, base, scale = 600, 70, 320, 270 / 600  # y axis from 0 to 600 ms
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 380" '
           'font-family="system-ui, sans-serif" font-size="13">',
           '<rect width="640" height="380" fill="#fcfcfb"/>',
           '<text x="20" y="28" font-size="15" font-weight="600" fill="#0b0b0b">'
           '95th percentile response time (median of 3 runs)</text>']
    for tick in range(0, top + 1, 100):
        y = base - tick * scale
        out.append(f'<line x1="{left}" x2="610" y1="{y}" y2="{y}" stroke="#e4e3df"/>'
                   f'<text x="{left - 8}" y="{y + 4}" text-anchor="end" fill="#52514e">{tick} ms</text>')
    for i, users in enumerate(LEVELS):
        x, value = 130 + i * 170, median(values[users])
        y = base - value * scale
        out.append(f'<path d="M{x},{base} V{y + 4} q0,-4 4,-4 h72 q4,0 4,4 V{base} Z" fill="#2a78d6"/>'
                   f'<text x="{x + 40}" y="{y - 8}" text-anchor="middle" fill="#0b0b0b">{value} ms</text>'
                   f'<text x="{x + 40}" y="{base + 22}" text-anchor="middle" fill="#52514e">'
                   f'{users} user{"s" if users > 1 else ""}</text>')
    y = base - LIMIT * scale
    out.append(f'<line x1="{left}" x2="610" y1="{y}" y2="{y}" stroke="#0b0b0b" stroke-dasharray="6 4"/>'
               f'<text x="610" y="{y - 6}" text-anchor="end" fill="#0b0b0b">'
               f'Limit at 30 users: {LIMIT} ms</text></svg>')
    (RESULTS / "chart.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    tables()
    chart()
