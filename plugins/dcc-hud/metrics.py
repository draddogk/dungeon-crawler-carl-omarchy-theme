#!/usr/bin/env python3
import json
from pathlib import Path

def cpu_snapshot():
    values = [int(x) for x in Path('/proc/stat').read_text().splitlines()[0].split()[1:]]
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    return sum(values), idle

import time
first_total, first_idle = cpu_snapshot()
time.sleep(0.15)
second_total, second_idle = cpu_snapshot()
delta = max(1, second_total - first_total)
cpu = round(100 * (1 - (second_idle - first_idle) / delta))
mem = {}
for line in Path('/proc/meminfo').read_text().splitlines():
    key, value = line.split(':', 1)
    mem[key] = int(value.strip().split()[0])
ram = round(100 * (mem['MemTotal'] - mem['MemAvailable']) / mem['MemTotal'])
import shutil
disk = shutil.disk_usage(str(Path.home()))
disk_pct = round(100 * disk.used / disk.total)
print(json.dumps({'cpu': cpu, 'ram': ram, 'disk': disk_pct}), flush=True)
