#!/usr/bin/env python3
"""Re-judge every run folder with the current check.py (exact path out/<task>.glb) and tabulate by task, arm and model.

Usage: score.py <runs dir> <out.csv> [--no-recheck]
Run folders are named <task>-<arm>-<model>-<rep> by eval/run.sh.
"""
import csv, json, statistics, subprocess, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILURE_TASKS = {"coin", "sign"}


def main():
    runs, out_csv = Path(sys.argv[1]), Path(sys.argv[2])
    rows = []
    for d in sorted(p for p in runs.iterdir() if p.is_dir()):
        task, arm, model, rep = d.name.split("-", 3)
        if "--no-recheck" not in sys.argv:
            subprocess.run([sys.executable, str(HERE / "check.py"), task, str(d / "out" / f"{task}.glb"), "--json", str(d / "score.json")],
                           capture_output=True, text=True)
        res = json.loads((d / "score.json").read_text()) if (d / "score.json").is_file() else {"pass": False, "checks": []}
        try:
            agent = json.loads((d / "agent.json").read_text())
        except Exception:
            agent = {}
        secs = next((int(l.split()[1]) for l in (d / "meta.txt").read_text().splitlines() if l.startswith("agent_seconds")), None) if (d / "meta.txt").is_file() else None
        sidecar = any(p.suffix == ".import" for p in (d / "out").glob("*"))
        rows.append({"task": task, "arm": arm, "model": model, "rep": rep, "pass": res["pass"], "import_sidecar": sidecar,
                     "failed": "; ".join(c["name"] for c in res["checks"] if not c["pass"]),
                     "cost_usd": round(agent["total_cost_usd"], 4) if agent.get("total_cost_usd") is not None else None, "turns": agent.get("num_turns"), "seconds": secs})
    with out_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cell = defaultdict(list)
    for r in rows:
        cell[(r["model"], r["task"], r["arm"])].append(r)
    arms = ["none", "line", "claudemd", "tool", "skill"]
    for model in sorted({r["model"] for r in rows}):
        print(f"\n### {model}\n")
        print("| task | " + " | ".join(arms) + " |")
        print("|---|" + "---|" * len(arms))
        for task in sorted({r["task"] for r in rows if r["model"] == model}, key=lambda t: (t not in FAILURE_TASKS, t)):
            cells = []
            for arm in arms:
                rs = cell.get((model, task, arm), [])
                cells.append(f"{sum(r['pass'] for r in rs)}/{len(rs)}" if rs else "-")
            print(f"| {task}{' (failure task)' if task in FAILURE_TASKS else ''} | " + " | ".join(cells) + " |")
        line = []
        for arm in arms:
            rs = [r for r in rows if r["model"] == model and r["arm"] == arm and r["task"] in FAILURE_TASKS]
            if rs:
                line.append(f"{arm}: {100 * sum(r['pass'] for r in rs) / len(rs):.0f}% pass on failure tasks (n={len(rs)}), "
                            f"median ${statistics.median(r['cost_usd'] for r in rs if r['cost_usd'] is not None):.3f} (runs with a recorded cost), "
                            f"median {statistics.median(r['seconds'] for r in rs if r['seconds'] is not None):.0f} s")
        print("\n" + "\n".join(f"- {l}" for l in line))


if __name__ == "__main__":
    main()
