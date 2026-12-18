#!/usr/bin/env python3
"""Opt-in preview of the ten DCC widgets on Omarchy 4.6.1."""
import argparse
import base64
from copy import deepcopy
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile

from manage_theme import ROOT, safe, verify_platform

SECTIONS = ("left", "centerBegin", "center", "centerEnd", "right", "tray")
ROOT_PREFIX = "~/.config/omarchy/dcc-portable/plugins/"
MAPPING = (
    ("omarchy.menu", "dcc-gate", "left", "dcc-gate/BarWidget.qml"),
    (None, "dcc-royal-bar", "left", "dcc-royal-bar/BarWidget.qml"),
    ("omarchy.workspaces", "omarchy.workspaces", "left", "dcc-workspaces/BarWidget.qml"),
    ("omarchy.clock", "omarchy.clock", "center", "dcc-clock/BarWidget.qml"),
    (None, "dcc-hud", "right", "dcc-hud/BarWidget.qml"),
    *((f"omarchy.{name}", f"dcc.{name}", "right", f"dcc-{name}/Panel.qml")
      for name in ("audio", "bluetooth", "network", "monitor", "power")),
)


def unique_json(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate key in JSON config: "+key)
        out[key] = value
    return out


def invalid_json(piece):
    raise ValueError("Unsupported JSON constant: "+piece)


def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_json, parse_constant=invalid_json)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def layout(doc):
    if not isinstance(doc, dict) or doc.get("version") != 1:
        raise ValueError("Expected an Omarchy shell.json with version 1")
    bar = doc.get("bar")
    if not isinstance(bar, dict) or bar.get("id", "omarchy.bar") != "omarchy.bar":
        raise ValueError("Expected Omarchy's built-in bar")
    if bar.get("position", "top") in {"left", "right"}:
        raise ValueError("This candidate only targets a horizontal bar")
    cfg = bar.get("layout")
    if not isinstance(cfg, dict) or any(not isinstance(v, list) for v in cfg.values()):
        raise ValueError("Expected bar.layout with arrays for its sections")
    return cfg


def entry_id(entry):
    return entry.get("id") if isinstance(entry, dict) else entry if isinstance(entry, str) else None


def locations(cfg, names):
    return [(section, i, row) for section, rows in cfg.items()
            for i, row in enumerate(rows) if entry_id(row) in names]


def plan(doc):
    result = deepcopy(doc)
    cfg = layout(result)
    changes = []
    for old, new, fallback, rel in MAPPING:
        matches = locations(cfg, (new, old) if old is not None else (new,))
        if len(matches) > 1:
            raise ValueError("Duplicate or existing replacement widget: "+new)
        if not matches:
            # Missing stock widgets may have been removed intentionally. Leave them off.
            if old is not None:
                continue
            section, index, before = fallback, len(cfg.get(fallback, [])), None
        else:
            section, index, before = matches[0]
            if section not in SECTIONS or old is None or entry_id(before) != old or (
                    isinstance(before, dict) and any(k in before for k in ("source", "type", "exec"))):
                raise ValueError("Existing custom widget left untouched: "+new)
        replacement = deepcopy(before) if isinstance(before, dict) else {}
        replacement.update(id=new, type="qml", source=ROOT_PREFIX+rel)
        if before is not None:
            cfg[section][index] = replacement
        else:
            cfg.setdefault(section, []).append(replacement)
        changes.append(dict(before=before, after=replacement, section=section))
    return result, changes


def managed_files():
    data = {}
    for line in (ROOT/"docs/plugin-sha256.txt").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        p = PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or p.parts[0] != "plugins" or p in data:
            raise ValueError("Invalid plugin inventory")
        path = ROOT.joinpath(*p.parts)
        safe(path)
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Plugin source differs from inventory: "+name)
        data[p] = raw
    if any(PurePosixPath("plugins", rel) not in data for _,_,_,rel in MAPPING):
        raise ValueError("Plugin inventory is incomplete")
    return data


def disk_matches(directory, data):
    if not directory.is_dir():
        return False
    seen = set()
    for p in directory.rglob("*"):
        if p.is_symlink():
            return False
        if p.is_dir():
            continue
        rel = PurePosixPath(p.relative_to(directory).as_posix())
        if not p.is_file() or rel not in data or p.read_bytes() != data[rel]:
            return False
        seen.add(rel)
    return seen == set(data)


def current(path):
    return path.read_bytes() if path.exists() else None


def compare_and_write(path, expected, data):
    safe(path)
    if current(path) != expected:
        raise ValueError("shell.json changed during this operation; refusing to overwrite it")
    if data is None:
        if expected is not None:
            path.unlink()
        return
    with tempfile.TemporaryDirectory(prefix=".dcc-shell-", dir=path.parent) as tmp:
        stage = Path(tmp)/"layout.json"
        stage.write_bytes(data)
        stage.chmod(path.stat().st_mode & 0o777 if expected is not None else 0o600)
        if current(path) != expected:
            raise ValueError("shell.json changed during this operation; refusing to overwrite it")
        os.replace(stage, path)


def preview_or_enable(config, dest, state, data, dry_run):
    verify_platform()
    runtime = Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy"))
    baseline = runtime / "config/omarchy/shell.json"
    existing = current(config)
    doc = read_json(existing if existing is not None else baseline.read_bytes())
    if state.exists():
        saved = read_json(state.read_bytes())
        if (disk_matches(dest, data) and
                all(any(entry == change["after"] for _, _, entry in locations(layout(doc), (change["after"]["id"],)))
                    for change in saved["changes"])):
            print("DCC plugins already enabled. No changes.")
            return
        raise ValueError("A previous DCC layout setup needs review; no changes made")
    if dest.exists():
        raise ValueError("An unmanaged dcc-portable directory already exists; no changes made")
    next_doc, changes = plan(doc)
    after = json_bytes(next_doc)
    for change in changes:
        row = change["after"]
        print(("WOULD REPLACE" if change["before"] is not None else "WOULD ADD")
              +f" [{change['section']}]: {row['id']}")
    print(f"Widget placements: {len(changes)}/10")
    if dry_run:
        print("Dry run. No changes made.")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    state.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    safe(dest)
    safe(state)
    with tempfile.TemporaryDirectory(prefix=".dcc-stage-", dir=dest.parent) as tmp:
        staged = Path(tmp) / "dcc-portable"
        staged.mkdir()
        for rel, raw in data.items():
            p = staged.joinpath(*rel.parts)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(raw)
        record = {"changes": changes,
                  "before": base64.b64encode(existing).decode() if existing is not None else None,
                  "after_sha256": hashlib.sha256(after).hexdigest()}
        fd = os.open(state, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(json_bytes(record))
        installed = False
        try:
            if dest.exists() or dest.is_symlink():
                raise ValueError("Plugin directory appeared during setup; left unchanged")
            staged.rename(dest)
            installed = True
            compare_and_write(config, existing, after)
        except Exception:
            if installed and disk_matches(dest, data):
                shutil.rmtree(dest)
            state.unlink()
            raise
    print("Enabled DCC layout. Original layout saved privately at:", state)


def remove(config, dest, state, data, dry_run):
    if not state.exists():
        print("No managed DCC layout to disable.")
        return
    saved = read_json(state.read_bytes())
    before = base64.b64decode(saved["before"], validate=True) if saved["before"] is not None else None
    existing = current(config)
    if existing is None:
        if before is not None:
            raise ValueError("shell.json is missing; original is still saved. No files removed.")
        after = None
    elif hashlib.sha256(existing).hexdigest() == saved["after_sha256"]:
        after = before
    else:
        doc = read_json(existing)
        cfg = layout(doc)
        for change in reversed(saved["changes"]):
            expected = change["after"]
            matches = locations(cfg, (expected["id"],))
            exact = [(s,i,e) for s,i,e in matches if e == expected]
            if not matches:
                continue  # Respect a user's manual removal.
            if len(exact) != 1 or len(matches) != 1:
                raise ValueError("A managed entry was edited or duplicated; left intact: "+expected["id"])
            section,i,_ = exact[0]
            rows = cfg[section]
            if change["before"] is None:
                del rows[i]
            else:
                prior_id = entry_id(change["before"])
                if prior_id != expected["id"] and locations(cfg, (prior_id,)):
                    raise ValueError("Stock widget already exists elsewhere; left intact: "+prior_id)
                rows[i] = change["before"]
        if any(isinstance(e, dict) and "/dcc-portable/" in str(e.get("source", ""))
               for rows in cfg.values() for e in rows):
            raise ValueError("Another layout entry still uses dcc-portable; no files removed")
        after = json_bytes(doc)
    if dest.exists() and not disk_matches(dest, data):
        raise ValueError("Installed plugin files were changed; no changes made")
    if dry_run:
        print("Would restore the original layout or undo only unchanged DCC entries.")
        print("Would remove the managed plugin files. No changes made.")
        return
    if existing != after:
        compare_and_write(config, existing, after)
    if dest.exists():
        with tempfile.TemporaryDirectory(prefix=".dcc-remove-", dir=dest.parent) as tmp:
            dest.rename(Path(tmp)/"dcc-portable")
    state.unlink()
    print("Disabled the DCC layout and removed its managed files.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("enable", "disable"))
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if os.geteuid() == 0:
        raise ValueError("Run as your regular user, not root")
    home = Path.home().resolve()
    base = home/".config/omarchy"
    config, dest, state = base/"shell.json", base/"dcc-portable", home/".local/state/dcc-portable/layout-backup.json"
    for path in (config, dest, state):
        safe(path)
    data = managed_files()
    handler = preview_or_enable if args.action == "enable" else remove
    if args.dry_run:
        handler(config, dest, state, data, True)
        return
    # Serialize operations by this tool without touching Omarchy's lock.
    state.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(state.parent/"operation.lock", os.O_CREAT | os.O_NOFOLLOW | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        handler(config, dest, state, data, False)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"ERROR: {exc}")
