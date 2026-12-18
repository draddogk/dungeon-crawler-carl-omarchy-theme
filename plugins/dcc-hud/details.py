#!/usr/bin/env python3
"""Read-only local system details for DCC Royal HUD dropdowns."""
import json
import os
import shutil
import subprocess


def fmt(n):
    for unit in ('B', 'KiB', 'MiB', 'GiB', 'TiB'):
        if n < 1024 or unit == 'TiB':
            return f'{n:.1f} {unit}'
        n /= 1024


def mem():
    values = {}
    with open('/proc/meminfo', encoding='utf-8') as f:
        for line in f:
            k, _, v = line.partition(':')
            if k in ('MemTotal', 'MemAvailable', 'SwapTotal', 'SwapFree'):
                values[k] = int(v.strip().split()[0]) * 1024
    total = values['MemTotal']
    available = values['MemAvailable']
    used = total - available
    swap_total = values.get('SwapTotal', 0)
    swap_used = swap_total - values.get('SwapFree', 0)
    summary = f'Used: {fmt(used)} / {fmt(total)}\nAvailable: {fmt(available)} ({available/total:.0%})\nSwap: {fmt(swap_used)} / {fmt(swap_total)}'
    body = 'TOP MEMORY PROCESSES\n' + processes('rss')
    return {'summary': summary, 'body': body}


def processes(sort):
    cmd = ['ps', '-eo', 'comm,%cpu,rss', '--no-headers', '--sort=-' + sort]
    try:
        lines = subprocess.check_output(cmd, text=True, timeout=3).splitlines()[:5]
        out = []
        for line in lines:
            parts = line.split()
            if len(parts) == 3:
                name, cpu, rss = parts
                out.append(f'{name[:17]:17} {cpu:>5}%  {fmt(int(rss)*1024):>9}')
        return '\n'.join(out) or 'No process data'
    except (OSError, subprocess.SubprocessError):
        return 'Process list unavailable'


def cpu():
    cores = os.cpu_count() or 1
    load = os.getloadavg()
    summary = f'Logical CPUs: {cores}\nLoad average: {load[0]:.2f} / {load[1]:.2f} / {load[2]:.2f}\nMP meter = CPU idle percentage'
    return {'summary': summary, 'body': 'TOP CPU PROCESSES\n' + processes('%cpu')}


def disk():
    usage = shutil.disk_usage(os.path.expanduser('~'))
    summary = f'Home filesystem\nUsed: {fmt(usage.used)} / {fmt(usage.total)}\nFree: {fmt(usage.free)} ({usage.free/usage.total:.0%})'
    try:
        out = subprocess.check_output(['df', '-h', '--output=target,size,used,avail,pcent'], text=True, timeout=3)
        lines = out.splitlines()
        body = 'MOUNTED FILESYSTEMS\n' + '\n'.join(lines[:9])
    except (OSError, subprocess.SubprocessError):
        body = 'Mount list unavailable'
    return {'summary': summary, 'body': body}


result = {}
for name, fn in [('ram', mem), ('cpu', cpu), ('disk', disk)]:
    try:
        result[name] = fn()
    except Exception as exc:
        result[name] = {'summary': f'Details unavailable: {exc}', 'body': ''}
print(json.dumps(result))
