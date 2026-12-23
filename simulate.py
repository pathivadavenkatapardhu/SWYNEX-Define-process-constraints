"""Validate warehouse jobs and simulate station queues. Usage: python simulate.py input.csv [schedule.csv]"""
import csv, sys
FIELDS = ["job_id", "station", "arrival_min", "process_min", "priority"]
STATIONS = [f"Station {i}" for i in range(1, 6)]
RANK = {"high": 0, "medium": 1, "low": 2}
QUEUE_LIMIT = 3

def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    errors, seen = [], set()
    if not rows:
        return rows, ["C07: input has no records"]
    for n, r in enumerate(rows, start=2):
        blank = [k for k in FIELDS if not (r.get(k) or "").strip()]
        if blank:
            errors.append(f"C07: line {n} missing {', '.join(blank)}")
            continue
        if r["station"] not in STATIONS: errors.append(f"C01: line {n} unknown station {r['station']}")
        if r["job_id"] in seen: errors.append(f"C08: line {n} duplicate {r['job_id']}")
        seen.add(r["job_id"])
        if not (r["arrival_min"].isdecimal() and 0 <= int(r["arrival_min"]) <= 60): errors.append(f"C09: line {n} bad arrival_min {r['arrival_min']}")
        if not (r["process_min"].isdecimal() and int(r["process_min"]) > 0): errors.append(f"C10: line {n} bad process_min {r['process_min']}")
        if r["priority"] not in RANK: errors.append(f"C11: line {n} bad priority {r['priority']}")
    return rows, errors

def simulate(rows):
    out, errors = [], []
    for s in STATIONS:
        todo = [dict(r, arrival_min=int(r["arrival_min"]), process_min=int(r["process_min"])) for r in rows if r["station"] == s]
        t = 0
        while todo:
            ready = [j for j in todo if j["arrival_min"] <= t]
            if not ready:
                t = min(j["arrival_min"] for j in todo); continue
            j = min(ready, key=lambda j: (RANK[j["priority"]], j["arrival_min"], j["job_id"]))
            todo.remove(j)
            j.update(start_min=t, wait_min=t - j["arrival_min"], end_min=t + j["process_min"])
            t = j["end_min"]; out.append(j)
        # queue length: jobs arrived but not yet started, checked at each arrival
        jobs = [j for j in out if j["station"] == s]
        for m in sorted({j["arrival_min"] for j in jobs}):
            q = sum(j["arrival_min"] <= m < j["start_min"] for j in jobs)
            if q > QUEUE_LIMIT: errors.append(f"C06: {s} has {q} waiting at minute {m}")
    return out, errors

if __name__ == "__main__":
    rows, errors = load(sys.argv[1])
    out = []
    if not errors: out, errors = simulate(rows)
    if errors:
        print("REJECTED", *errors, sep="\n"); sys.exit(1)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", newline="") as f:
            w = csv.DictWriter(f, FIELDS + ["start_min", "wait_min", "end_min"]); w.writeheader(); w.writerows(out)
    print(f"ACCEPTED: {len(out)} jobs, total wait {sum(j['wait_min'] for j in out)} min, max wait {max(j['wait_min'] for j in out)} min")
    for s in STATIONS:
        js = [j for j in out if j["station"] == s]
        if js: print(f"{s}: {len(js)} jobs, busy {sum(j['process_min'] for j in js)} min, finish {max(j['end_min'] for j in js)}, total wait {sum(j['wait_min'] for j in js)}")
