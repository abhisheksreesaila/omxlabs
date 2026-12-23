"""Check the downloadable records used by the omxplorer and omxcode demos."""
import csv
import hashlib
import json
import sqlite3
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]


class DemoEvidence(unittest.TestCase):
    def test_grip_sample(self):
        data = SITE / "omxplorer/grip-v1"
        manifest = json.loads((data / "manifest.json").read_text())
        sample = data / "sample.csv"
        self.assertEqual(hashlib.sha256(sample.read_bytes()).hexdigest(), manifest["sample_sha256"])
        expected = manifest["robot-small"]
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE fleet (episode TEXT PRIMARY KEY, success INT, missed_grasp INT, regrasps INT, slipped INT)")
        with sample.open(newline="") as f:
            rows = csv.reader(f)
            self.assertEqual(next(rows), ["episode", "success", "missed_grasp", "regrasps", "slipped"])
            db.executemany("INSERT INTO fleet VALUES (?,?,?,?,?)", rows)
        self.assertEqual(db.execute("SELECT count(*) FROM fleet").fetchone()[0], expected["rows"])
        self.assertEqual(db.execute((data / manifest["sql"]).read_text()).fetchone(),
                         (expected["failed_runs"], expected["flagged"]))
        self.assertEqual(db.execute("SELECT * FROM fleet WHERE episode='F00118'").fetchone(),
                         ("F00118", 0, 1, 0, 0))

    def test_episode_replay(self):
        trace = json.loads((SITE / "omxplorer/grip-v1/trace.json").read_text())
        self.assertEqual(trace["fps"], 15)
        self.assertEqual(len(trace["gripper"]), 244)
        self.assertEqual(trace["events"], [{"frame": 80, "event": "close"},
                                           {"frame": 203, "event": "open"}])
        self.assertEqual(trace["gripper"][190:193], [0.97357, 0.96476, 0.91189])
        self.assertLess(trace["gripper"][203], 0.1)

    def test_shared_project_menu(self):
        for asset in ["projects.js", "projects.css"]:
            for app in ["omxcore", "omxcode"]:
                self.assertEqual((SITE / app / asset).read_bytes(), (SITE / "assets" / asset).read_bytes())

    def test_paper_style_is_one_file(self):
        for app in ["omxcore", "omxcode"]:
            self.assertEqual((SITE / app / "paper.css").read_bytes(), (SITE / "assets/paper.css").read_bytes(), app)
        # omxqua src/paper.css is the master; only the font path differs
        self.assertEqual((SITE / "omxqua/src/paper.css").read_text(), (SITE / "assets/paper.css").read_text().replace("omxqua/fonts/", "../fonts/"))
        self.assertEqual((SITE / "omxqua/src/paper-dark.css").read_bytes(), (SITE / "omxcode/paper-dark.css").read_bytes())
        for app in ["omxcore", "omxcode"]:
            self.assertEqual((SITE / app / "paper-skin.css").read_text().replace("omxqua/fonts/", "../fonts/"), (SITE / "omxqua/src/paper-skin.css").read_text(), app)
        self.assertEqual((SITE / "omxcode/tour.js").read_bytes(), (SITE / "assets/tour.js").read_bytes())

    def test_every_paper_page_names_its_author(self):
        pages = [p for p in SITE.rglob("*.html") if 'paper.css"' in p.read_text()] + [SITE / "omxqua/craft.html", SITE / "omxqua/research.html"]
        self.assertGreaterEqual(len(pages), 2)
        for p in pages:
            self.assertIn('href="https://profile.omxlabs.tech/"', p.read_text(), p)

    def test_every_page_people_read_is_on_paper(self):
        """Light paper everywhere except omxome (the owner's choice: dark), the slides and the learning deck."""
        dark = {"omxcode/omxome.html"}
        left = [str(p.relative_to(SITE)) for p in SITE.rglob("*.html") if "oq-night" in p.read_text().split("<body", 1)[0]
                and "deck" not in p.name and not {"learn", "launch", "build"} & set(p.relative_to(SITE).parts)]
        self.assertEqual([p for p in left if p not in dark], [])

    def test_settings_tools(self):
        trace = json.loads((SITE / "omxcode/img/host/trace.json").read_text())
        before, opened, closed = [set(step["tools"]) for step in trace["screens"]]
        self.assertEqual([len(before), len(opened), len(closed)], [17, 24, 17])
        self.assertEqual(before, closed)
        self.assertIn("settings-done", opened - closed)
        page = (SITE / "omxcode/index.html").read_text()
        for claim in ["gives an agent 17 tools", "Open Settings and it has 24", "back to 17", "gains seven tools"]:
            self.assertIn(claim, page)
        self.assertEqual(trace["stale_call"]["name"], "settings-done")
        self.assertTrue(trace["stale_call"]["isError"])


if __name__ == "__main__":
    unittest.main()
