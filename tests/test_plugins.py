import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

KIT = Path(__file__).resolve().parents[1]


class PluginsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.home = root/"different-user"
        self.config = self.home/".config/omarchy/shell.json"
        self.dest = self.config.parent/"dcc-portable"
        self.stock = {"version": 1, "bar": {"position": "top", "layout": {
            "left": [{"id":"omarchy.menu"}, "omarchy.workspaces", {"id":"unrelated.left"}],
            "center": [{"id":"omarchy.clock", "format":"HH:mm"}],
            "right": [{"id":"omarchy.tray"}, {"id":"unrelated.right", "kept":True},
                      *({"id":f"omarchy.{name}"} for name in
                        ("audio","bluetooth","network","monitor","power"))],
        }}, "plugins":[{"id":"keep.plugin", "setting":[1,2]}]}
        self.stock_bytes = (json.dumps(self.stock, indent=1)+"\n").encode()
        fallback = root/"runtime/config/omarchy/shell.json"
        fallback.parent.mkdir(parents=True)
        fallback.write_bytes(self.stock_bytes)
        bins = root/"bin"
        bins.mkdir()
        for name in ("omarchy","pacman","hyprctl","qs"):
            script = bins/name
            script.write_text("#!/bin/sh\n"+('echo "omarchy 4.6.1-1"\n' if name=="pacman" else "exit 0\n"))
            script.chmod(0o755)
        self.env = os.environ | {"HOME":str(self.home), "OMARCHY_PATH":str(root/"runtime"),
                                 "PATH":f"{bins}:{os.environ['PATH']}"}

    def run_kit(self, *args, code=0):
        p = subprocess.run(["bash", KIT/"plugins.sh", *args], env=self.env,
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, code, p.stdout+p.stderr)
        return p.stdout+p.stderr

    def write(self, raw=None):
        self.config.parent.mkdir(parents=True, exist_ok=True)
        self.config.write_bytes(self.stock_bytes if raw is None else raw)

    def test_clean_home_ten_widgets_and_revert_to_defaults(self):
        self.assertIn("10/10", self.run_kit("enable","--dry-run"))
        self.assertFalse(self.home.exists())
        self.assertIn("10/10", self.run_kit("enable"))
        enabled = self.config.read_bytes()
        doc = json.loads(enabled)
        entries = [e for rows in doc["bar"]["layout"].values() for e in rows if isinstance(e,dict) and e.get("type")=="qml"]
        self.assertEqual(len(entries),10)
        self.assertEqual(doc["plugins"],self.stock["plugins"])
        self.assertEqual([e for e in entries if e["id"]=="omarchy.clock"][0]["format"],"HH:mm")
        for entry in entries:
            self.assertTrue((self.home/entry["source"][2:]).is_file(),entry)
        self.assertTrue((self.dest/"plugins/dcc-shared/qmldir").is_file())
        self.assertNotIn(b"different-user",enabled)
        self.assertIn("already enabled",self.run_kit("enable"))
        self.assertEqual(self.config.read_bytes(),enabled)
        self.assertIn("Would remove",self.run_kit("disable","--dry-run"))
        self.assertTrue(self.dest.exists())
        self.run_kit("disable")
        self.assertFalse(self.config.exists())
        self.assertFalse(self.dest.exists())

    def test_exact_rollback_and_with_unrelated_edits(self):
        self.write()
        self.run_kit("enable")
        self.run_kit("disable")
        self.assertEqual(self.config.read_bytes(),self.stock_bytes)
        self.run_kit("enable")
        doc=json.loads(self.config.read_bytes())
        doc["plugins"][0]["new"]=True
        doc["bar"]["layout"]["left"].append({"id":"added-after-install"})
        self.write(json.dumps(doc).encode())
        self.run_kit("disable")
        after=json.loads(self.config.read_bytes())
        expected=json.loads(self.stock_bytes)
        expected["plugins"][0]["new"]=True
        expected["bar"]["layout"]["left"].append({"id":"added-after-install"})
        self.assertEqual(after,expected)

    def test_refuses_existing_custom_widget_and_edited_widget(self):
        self.stock["bar"]["layout"]["center"][0]["source"]="~/custom-clock.qml"
        self.write(json.dumps(self.stock).encode())
        self.assertIn("Existing custom widget",self.run_kit("enable","--dry-run",code=1))
        self.assertFalse(self.dest.exists())
        self.write()
        self.run_kit("enable")
        doc=json.loads(self.config.read_bytes())
        doc["bar"]["layout"]["center"][0]["format"]="changed since enable"
        self.write(json.dumps(doc).encode())
        self.assertIn("left intact",self.run_kit("disable",code=1))
        self.assertTrue(self.dest.exists())

    def test_read_only_helpers_return_valid_json(self):
        self.home.mkdir()
        for name in ("dcc-hud/metrics.py","dcc-hud/details.py","dcc-royal-bar/dashboard.py"):
            p = subprocess.run([sys.executable, KIT/"plugins"/name], env=self.env,
                               capture_output=True,text=True,timeout=6,check=True)
            self.assertIsInstance(json.loads(p.stdout),dict)
        self.assertEqual(list(self.home.iterdir()),[])


if __name__=="__main__":
    unittest.main(verbosity=2)
