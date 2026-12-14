"""Turn the outputs of `repro_benchmark.py uproot` and `repro_benchmark.py rdataloader` into results/latest.json.

    python summarize.py results/uproot.txt results/rdataloader.txt > results/latest.json
"""

import datetime
import json
import os
import platform
import re
import sys


def machine():
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo") as f:
            cpu = re.search(r"model name\s*:\s*(.+)", f.read()).group(1).strip()
    except (OSError, AttributeError):
        pass
    try:
        with open("/proc/meminfo") as f:
            ram = int(re.search(r"MemTotal:\s*(\d+)", f.read()).group(1)) / 1024 ** 2
        return f"{cpu}, {os.cpu_count()} cores, {ram:.0f} GB RAM"
    except (OSError, AttributeError):
        return f"{cpu}, {os.cpu_count()} cores"


rows, root_version = [], None
for path in sys.argv[1:]:
    with open(path) as f:
        for line in f:
            if m := re.match(r"ROOT (\S+) from", line):
                root_version = m.group(1)
            # "<name>  setup ep1 ... ep10 total peakRSS"
            if m := re.match(r"^(uproot \(in memory\)|RDataLoader eager)\s+(.+?)\s+([\d.]+)G$", line.rstrip()):
                values = [float(v) for v in m.group(2).split()]
                setup, epochs, total = values[0], values[1:-1], values[-1]
                rows.append([m.group(1), setup, epochs[0], round(sum(epochs[1:]) / len(epochs[1:]), 2), total,
                             f"{m.group(3)} GB"])

by_name = {r[0]: r for r in rows}
summary = ""
if len(by_name) == 2:
    u, r = by_name["uproot (in memory)"], by_name["RDataLoader eager"]
    summary = (f"10 epochs: {r[4]:.2f} s with RDataLoader vs {u[4]:.2f} s with uproot; "
               f"later epochs {r[3]:.2f} s vs {u[3]:.2f} s")

json.dump({
    "date": datetime.date.today().isoformat(),
    "root_version": root_version,
    "machine": machine(),
    "summary": summary,
    "table": {
        "columns": ["loader", "setup [s]", "epoch 1 [s]", "later epochs [s]", "total [s]", "peak RSS"],
        "rows": rows,
    },
}, sys.stdout, indent=2)
print()
