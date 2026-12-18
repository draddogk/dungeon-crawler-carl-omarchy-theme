#!/usr/bin/env python3
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile

KIT = Path(__file__).resolve().parents[1]


class KitTest(unittest.TestCase):
    def test_core_in_fresh_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "other-local-account"
            config = home / ".config/omarchy"
            config.mkdir(parents=True)
            shell = config / "shell.json"
            original = '{"unrelated": {"plugins": ["retain-me"]}}\n'
            shell.write_text(original)
            tools = Path(tmp) / "bin"
            tools.mkdir()
            for name in ("omarchy", "pacman", "hyprctl", "qs"):
                f = tools / name
                f.write_text("#!/bin/sh\n" + ('echo "omarchy ${MOCK_VERSION:-4.6.1-1}"\n' if name == 'pacman' else "exit 0\n"))
                f.chmod(0o755)
            env = os.environ | {"HOME": str(home), "PATH": f"{tools}:{os.environ['PATH']}"}
            dest = config / "themes/dungeon-crawler-carl-omarchy"
            def run(script, *args, code=0):
                p = subprocess.run(["bash", KIT / script, *args], env=env, capture_output=True, text=True)
                self.assertEqual(p.returncode, code, p.stdout + p.stderr)
                return p.stdout + p.stderr
            env["MOCK_VERSION"] = "4.7.0-1"
            self.assertIn("Unsupported", run("install.sh", code=1))
            self.assertFalse(dest.exists())
            env["MOCK_VERSION"] = "4.6.1-1"
            self.assertIn("WOULD INSTALL", run("install.sh", "--dry-run"))
            self.assertFalse(dest.exists())
            self.assertIn("Installed:", run("install.sh"))
            before = {f: f.stat().st_mtime_ns for f in dest.iterdir()}
            self.assertIn("Already installed", run("install.sh"))
            self.assertEqual(before, {f: f.stat().st_mtime_ns for f in dest.iterdir()})
            name = home / ".local/state/omarchy/current/theme.name"
            name.parent.mkdir(parents=True)
            name.write_text("dungeon-crawler-carl-omarchy\n")
            self.assertIn("Switch", run("uninstall.sh", code=1))
            name.write_text("other-theme\n")
            extra = dest / "local-settings"
            extra.write_text("retain")
            self.assertIn("modified theme", run("uninstall.sh", code=1))
            self.assertIn("Existing theme differs", run("install.sh", code=1))
            self.assertEqual(extra.read_text(), "retain")
            extra.unlink()
            self.assertIn("WOULD REMOVE", run("uninstall.sh", "--dry-run"))
            self.assertTrue(dest.exists())
            self.assertIn("Removed:", run("uninstall.sh"))
            self.assertFalse(dest.exists())
            self.assertEqual(shell.read_text(), original)
            self.assertIn("Not installed", run("uninstall.sh"))

    def test_export_excludes_system_personal_and_art(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            archive = tmp / "v3.tar.gz"
            output = tmp / "review.zip"
            files = {
                "payload/hud-plugin/BarWidget.qml": b'Item {}',
                "payload/dcc-shared/Helper.qml": b'Item {}',
                "payload/dcc-clock/BarWidget.qml": b'Item { property string path: "/home/privateuser/file" }',
                "payload/dcc-shared/optional-icon.svg": b"<svg/>",
                "payload/shell-json/shell.json": b"PERSONAL_CONFIG",
                "payload/menu-qml/Menu.qml": b"SYSTEM_QML",
                "payload/dcc-theme/backgrounds/book.png": b"WALLPAPER",
            }
            manifest = {"format": 1, "files": {k: hashlib.sha256(v).hexdigest() for k,v in files.items()}}
            with tarfile.open(archive, "w:gz") as tar:
                for name, content in sorted((files | {"manifest.json": json.dumps(manifest).encode()}).items()):
                    entry = tarfile.TarInfo("dcc-omarchy-recovery/" + name)
                    entry.size = len(content)
                    tar.addfile(entry, io.BytesIO(content))
            argv = [sys.executable, str(KIT / "tools/export_plugin_sources.py"), str(archive), str(output)]
            run = subprocess.run(argv, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout+run.stderr)
            self.assertIn("1/10", run.stdout)
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            with zipfile.ZipFile(output) as z:
                self.assertEqual(set(z.namelist()), {"PRIVATE-REVIEW.txt", "SOURCE-REVIEW.json",
                    "plugins/dcc-hud/BarWidget.qml", "plugins/dcc-shared/Helper.qml"})
                self.assertNotIn(b"privateuser", z.read("SOURCE-REVIEW.json"))
            before = output.read_bytes()
            err = subprocess.run(argv, capture_output=True)
            self.assertNotEqual(err.returncode, 0)
            self.assertEqual(output.read_bytes(), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
