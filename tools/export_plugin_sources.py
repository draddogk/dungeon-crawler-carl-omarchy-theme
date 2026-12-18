#!/usr/bin/env python3
"""Make a private source-only review ZIP from a verified DCC v3 archive."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tarfile
import tempfile
import zipfile

PLUGINS = {
    "hud-plugin": ("dcc-hud", "BarWidget.qml"),
    **{name: (name, "BarWidget.qml") for name in
       ("dcc-gate", "dcc-royal-bar", "dcc-workspaces", "dcc-clock")},
    **{name: (name, "Panel.qml") for name in
       ("dcc-audio", "dcc-bluetooth", "dcc-network", "dcc-monitor", "dcc-power")},
    "dcc-shared": ("dcc-shared", None),
}
BASE = "dcc-omarchy-recovery"
ALLOWED = {".qml", ".js", ".mjs", ".py", ".sh", ".toml"}
METADATA = {"manifest.json", "qmldir", "LICENSE", "LICENSE.md", "NOTICE", "NOTICE.md"}
MAX_ONE = 1024 * 1024
MAX_TOTAL = 12 * 1024 * 1024
MAX_MEMBERS = 20_000
PRIVATE = re.compile(
    r"(?:/(?:home|Users|run/user)/[^\s/\"']+|~/Downloads/|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|"
    r"AIza[A-Za-z0-9_-]{25,}|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,})\b|"
    r"""\b(?:api[_-]?key|password|secret|access[_-]?token)\s*[:=]\s*['"][^'"]+['"]"""
    r")", re.I,
)
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]*\Z")


def read_limited(tar, member, limit):
    if not member.isfile() or member.size > limit:
        raise ValueError("Unexpected member type or size")
    with tar.extractfile(member) as stream:
        data = stream.read(limit + 1)
    if len(data) != member.size:
        raise ValueError("Unexpected member size")
    return data


def collect(archive):
    files = {}
    report = {"included_plugins": [], "skipped": [], "missing_entries": []}
    total = 0
    manifest = None
    seen = set()
    no_git = {".git", "__pycache__", "backup", "backups", "tests", "node_modules"}
    # Stream through the archive without extracting anything to disk.
    with tarfile.open(archive, mode="r|gz") as tar:
        for index, member in enumerate(tar):
            if index >= MAX_MEMBERS:
                raise ValueError("Too many archive members")
            name = PurePosixPath(member.name)
            if name.is_absolute() or ".." in name.parts or name in seen:
                raise ValueError("Unsafe or duplicate archive entry")
            seen.add(name)
            if name.parts == (BASE, "manifest.json"):
                manifest = json.loads(read_limited(tar, member, MAX_ONE))
                continue
            if (len(name.parts) < 4 or name.parts[:2] != (BASE, "payload")
                    or name.parts[2] not in PLUGINS or member.isdir()):
                continue
            plugin, _ = PLUGINS[name.parts[2]]
            rel = PurePosixPath(*name.parts[3:])
            if any(not SAFE_NAME.fullmatch(p) or p.lower() in no_git for p in rel.parts):
                report["skipped"].append({"plugin": plugin, "reason": "non-release path"})
                continue
            if rel.name not in METADATA and rel.suffix not in ALLOWED:
                report["skipped"].append({"plugin": plugin, "file": rel.as_posix(),
                                          "reason": "not approved text source"})
                continue
            if total + member.size > MAX_TOTAL:
                raise ValueError("Too much candidate source for a review export")
            raw = read_limited(tar, member, MAX_ONE)
            total += len(raw)
            content = raw.decode("utf-8")
            if PRIVATE.search(content):
                report["skipped"].append({"plugin": plugin, "file": rel.as_posix(),
                                          "reason": "possible private or machine-specific content"})
                continue
            files[f"plugins/{plugin}/{rel}"] = ("/".join(name.parts[1:]), raw)
    if not isinstance(manifest, dict) or manifest.get("format") != 1 or not isinstance(manifest.get("files"), dict):
        raise ValueError("Missing or unsupported backup checksum manifest")
    for rel, raw in files.values():
        if hashlib.sha256(raw).hexdigest() != manifest["files"].get(rel):
            raise ValueError("Source file checksum does not match backup")
    for plugin, entry in PLUGINS.values():
        if entry is None:
            if any(p.startswith(f"plugins/{plugin}/") for p in files):
                report["included_shared_support"] = plugin
        elif f"plugins/{plugin}/{entry}" in files:
            report["included_plugins"].append(plugin)
        else:
            report["missing_entries"].append(f"{plugin}/{entry}")
    return files, report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output = args.output.expanduser()
    if args.output.exists() or args.output.is_symlink():
        raise ValueError("Output already exists; choose a new name")
    files, report = collect(args.archive.expanduser())
    if not files:
        raise ValueError("No reviewable plugin source found")
    fd, temporary = tempfile.mkstemp(prefix=".dcc-review-", dir=args.output.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as z:
            for name, (_, raw) in sorted(files.items()):
                z.writestr(name, raw)
            z.writestr("SOURCE-REVIEW.json", json.dumps(report, indent=2) + "\n")
            z.writestr("PRIVATE-REVIEW.txt",
                       "Candidate source only. Inspect for personal data, dependencies, and rights.\n"
                       "Do not publish this export. It excludes the recovery manifest, shell.json,\n"
                       "system files, icons, screenshots, and wallpapers.\n")
        os.link(temporary, args.output)
    finally:
        os.unlink(temporary)
    print(f"Plugin entry points included: {len(report['included_plugins'])}/10")
    print(f"Files excluded by source/privacy filters: {len(report['skipped'])}")
    print("CREATED:", args.output)
    print("Review the ZIP for private details before sharing; do not publish.")
    if report["missing_entries"]:
        print("Check SOURCE-REVIEW.json for missing or excluded plugin entry points.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, tarfile.TarError) as e:
        sys.exit(f"ERROR: {e}")
