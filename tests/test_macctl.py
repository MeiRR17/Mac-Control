import json
import tempfile
import unittest
from pathlib import Path
from macctl import wispr_status,profile_plan,downloads_plan

class TestMacControl(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def save(self,data):
        p=self.root/"test.json"; p.write_text(json.dumps(data)); return p
    def test_wispr(self):
        p=self.save({"prefs":{"user":{"hideAppInDock":True,"openAtLogin":True,"shortcuts":{"2+58+59":"ptt"}},"cache":{"splitKeybinds":[{"shortcut":[2,58,59],"value":"ptt"}]}}})
        self.assertTrue(all(wispr_status(p).values()))
    def test_wispr_missing(self):
        self.assertEqual(wispr_status(self.root/"missing"),{"available":False})
    def test_profile_deduplicate(self):
        self.assertEqual(profile_plan(self.save({"x":["Terminal","Terminal"]}),"x"),["Terminal"])
    def test_profile_reject_flags(self):
        for a in ("-a","/tmp/app",""):
            with self.assertRaises(ValueError):
                profile_plan(self.save({"x":[a]}),"x")
    def test_downloads_readonly(self):
        (self.root/"x.PDF").touch()
        (self.root/"x.zip").touch()
        (self.root/".hidden.pdf").touch()
        (self.root/"folder.pdf").mkdir()
        (self.root/"link.pdf").symlink_to(self.root/"x.PDF")
        before=set(self.root.iterdir())
        self.assertEqual(downloads_plan(self.root),{"Archives":1,"Documents":1})
        self.assertEqual(set(self.root.iterdir()),before)
if __name__=="__main__":
    unittest.main()
