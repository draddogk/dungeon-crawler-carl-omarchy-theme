#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import time

def read_cpu():
    with open("/proc/stat") as f:
        values = list(map(int, f.readline().split()[1:]))
    idle = values[3] + values[4]
    total = sum(values)
    return idle, total

def cpu_percent():
    old_idle, old_total = read_cpu()
    time.sleep(0.12)
    idle, total = read_cpu()
    delta = total - old_total
    if delta <= 0:
        return 0
    return max(0, min(100, round(100 * (1 - (idle - old_idle) / delta))))

def memory_percent():
    values = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, value = line.split(":", 1)
            values[key] = int(value.strip().split()[0])
    total = values["MemTotal"]
    available = values["MemAvailable"]
    return round(100 * (total - available) / total)

def room():
    try:
        result = subprocess.run(
            ["hyprctl", "activeworkspace", "-j"],
            capture_output=True, text=True, timeout=2, check=True
        )
        data = json.loads(result.stdout)
        return data.get("name") or str(data.get("id", "?"))
    except Exception:
        return "UNKNOWN"

disk = shutil.disk_usage(os.path.expanduser("~"))

print(json.dumps({
    "cpu": cpu_percent(),
    "ram": memory_percent(),
    "disk": round(100 * disk.used / disk.total),
    "room": room()
}))
