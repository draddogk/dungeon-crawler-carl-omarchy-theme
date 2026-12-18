#!/usr/bin/env python3
"""Install only the portable DCC palette. Never edit shell.json or vendor files."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib

SLUG = "dungeon-crawler-carl-omarchy"
ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "colors.toml": ROOT / "theme/colors.toml",
    "shell.toml": ROOT / "theme/shell.toml",
    "LICENSE": ROOT / "LICENSE",
}
MARKER = ".dcc-portable-theme"
STAMP = "dungeon-crawler-carl-omarchy: portable core v1\n"


def safe(path):
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError(f"Refusing path with a symbolic link: {path}")


def installed_matches(dest):
    return (dest.is_dir()
            and {p.name for p in dest.iterdir()} == {*FILES, MARKER}
            and all(p.is_file() and not p.is_symlink() for p in dest.iterdir())
            and (dest / MARKER).read_text() == STAMP
            and all(path.read_bytes() == (dest / name).read_bytes()
                    for name, path in FILES.items()))


def verify_platform():
    for command in ("pacman", "omarchy", "hyprctl", "qs"):
        if not shutil.which(command):
            # Quickshell also ships a long-form executable on some systems.
            if command == "qs" and shutil.which("quickshell"):
                continue
            raise ValueError(f"Missing {command}; this kit targets Omarchy 4.6.1.")
    result = subprocess.run(["pacman", "-Q", "omarchy"], capture_output=True,
                            text=True, check=True, timeout=8)
    package = result.stdout.split()
    if len(package) != 2 or package[0] != "omarchy" or package[1].split("-", 1)[0] != "4.6.1":
        raise ValueError(f"Unsupported Omarchy version: {result.stdout.strip()!r}; expected 4.6.1.")
    print("Detected:", result.stdout.strip())


def ensure_inactive(home, dest):
    state = home / ".local/state/omarchy/current"
    current = state / "theme"
    if current.is_symlink() and current.resolve() == dest:
        raise ValueError("Switch to another Omarchy theme before uninstalling.")
    saved_name = state / "theme.name"
    if saved_name.is_file():
        name = saved_name.read_text().strip().lower().replace(" ", "-")
        if name == SLUG:
            raise ValueError("Switch to another Omarchy theme before uninstalling.")
    if current.is_dir() and all((current / name).is_file() and
                                (current / name).read_bytes() == source.read_bytes()
                                for name, source in FILES.items() if name.endswith(".toml")):
        raise ValueError("The active theme matches this kit. Switch themes before uninstalling.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if os.geteuid() == 0:
        raise ValueError("Run as your regular desktop user, not root.")
    home = Path.home().resolve()
    dest = home / ".config/omarchy/themes" / SLUG
    safe(dest)
    for name in ("colors.toml", "shell.toml"):
        tomllib.loads(FILES[name].read_text())
    if args.action == "install":
        verify_platform()
        if dest.exists():
            if installed_matches(dest):
                print("Already installed. No changes.")
                return
            raise ValueError(f"Existing theme differs; left unchanged: {dest}")
        if args.dry_run:
            print("WOULD INSTALL:", dest, "(palette only; not activated)")
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        safe(dest)
        # A staged sibling and atomic rename prevent partially installed themes.
        with tempfile.TemporaryDirectory(prefix=".dcc-stage-", dir=dest.parent) as tmp:
            staged = Path(tmp) / SLUG
            staged.mkdir()
            for name, source in FILES.items():
                shutil.copyfile(source, staged / name)
            (staged / MARKER).write_text(STAMP)
            if dest.exists() or dest.is_symlink():
                raise ValueError(f"Destination appeared during install; left unchanged: {dest}")
            staged.rename(dest)
        print("Installed:", dest)
        print("To activate: omarchy theme set", SLUG)
    else:
        if not dest.exists():
            print("Not installed. No changes.")
            return
        if not installed_matches(dest):
            raise ValueError(f"Unrecognized or modified theme; nothing removed: {dest}")
        ensure_inactive(home, dest)
        if args.dry_run:
            print("WOULD REMOVE:", dest)
            return
        with tempfile.TemporaryDirectory(prefix=".dcc-remove-", dir=dest.parent) as tmp:
            dest.rename(Path(tmp) / SLUG)
        print("Removed:", dest)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"ERROR: {error}")
