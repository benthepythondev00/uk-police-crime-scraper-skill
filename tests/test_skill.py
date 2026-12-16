"""Offline tests for the UK Police Crime Scraper agent skill package."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "uk-police-crime-scraper"
SKILL_MD = SKILL_DIR / "SKILL.md"
SCRIPT = SKILL_DIR / "scripts" / "query_uk_police_crime.py"
ACTOR_URL = "https://apify.com/benthepythondev/uk-police-crime-scraper"

sys.path.insert(0, str(SKILL_DIR / "scripts"))
import query_uk_police_crime as q  # noqa: E402


class FrontmatterTests(unittest.TestCase):
    def setUp(self):
        self.text = SKILL_MD.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", self.text, re.S)
        self.assertIsNotNone(m, "SKILL.md must start with YAML frontmatter")
        self.meta = {}
        for line in m.group(1).splitlines():
            key, _, value = line.partition(":")
            self.meta[key.strip()] = value.strip()
        self.body = m.group(2)

    def test_name_format(self):
        self.assertEqual(self.meta.get("name"), "uk-police-crime-scraper")
        self.assertRegex(self.meta["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(self.meta["name"]), 64)

    def test_description(self):
        desc = self.meta.get("description", "")
        self.assertTrue(20 <= len(desc) <= 1024, len(desc))
        for word in ("UK", "police", "Apify"):
            self.assertIn(word, desc)

    def test_progressive_disclosure(self):
        self.assertLess(len(self.text.splitlines()), 220)
        self.assertIn("references/actor-inputs.md", self.body)
        self.assertIn("references/output-fields.md", self.body)
        self.assertIn("references/police-uk-api.md", self.body)
        self.assertIn("examples/real-sample-output.json", self.body)

    def test_public_prose_hygiene(self):
        for path in [
            SKILL_MD, ROOT / "README.md", ROOT / "llms.txt",
            SKILL_DIR / "references" / "actor-inputs.md",
            SKILL_DIR / "references" / "output-fields.md",
            SKILL_DIR / "references" / "police-uk-api.md",
        ]:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"em dash in {path.name}")
            self.assertNotIn("\u2013", text, f"en dash in {path.name}")
            self.assertNotIn("github.io", text)
            self.assertNotIn("stripe.com", text)
            self.assertNotIn("gumroad", text)
            self.assertNotIn("rapidapi", text.lower())
            self.assertNotIn("paypal.com", text.lower())

    def test_attribution_and_cost(self):
        self.assertIn(ACTOR_URL, self.text)
        self.assertIn("0.002", self.text)
        self.assertIn("maxTotalChargeUsd", self.text)
        self.assertIn("maxResults", self.text)
        self.assertIn("latitude", self.text)
        self.assertIn("longitude", self.text)
        self.assertIn("2026-10", self.text)


class ScriptTests(unittest.TestCase):
    def args(self, **over):
        base = dict(
            lat=51.5074, lng=-0.1278, month="2026-10", max_results=10,
            category="", outcome="", street="", max_charge_usd=None,
            timeout=300, token=None, dry_run=True, output=None,
        )
        base.update(over)
        return argparse.Namespace(**base)

    def test_payload_and_validation(self):
        payload = q.build_payload(self.args())
        self.assertEqual(payload, {
            "latitude": 51.5074, "longitude": -0.1278, "month": "2026-10", "maxResults": 10,
        })
        self.assertEqual(q.build_payload(self.args(month=""))["maxResults"], 10)
        self.assertNotIn("month", q.build_payload(self.args(month="   ")))
        self.assertEqual(q.build_payload(self.args(max_results=1))["maxResults"], 1)
        self.assertEqual(q.build_payload(self.args(max_results=1000))["maxResults"], 1000)
        with self.assertRaises(ValueError):
            q.build_payload(self.args(max_results=0))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(max_results=1001))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(lat=91))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(lng=-181))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(month="2026-13"))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(month="October 2026"))

    def test_cost_cap(self):
        self.assertEqual(q.cost_cap({"maxResults": 10}, None), 0.02005)
        self.assertEqual(q.cost_cap({"maxResults": 1}, None), 0.00205)
        self.assertEqual(q.cost_cap({"maxResults": 1000}, None), 2.00005)
        self.assertEqual(q.cost_cap({"maxResults": 10}, 0.25), 0.25)
        with self.assertRaises(ValueError):
            q.cost_cap({"maxResults": 10}, 0)
        with self.assertRaises(ValueError):
            q.cost_cap({"maxResults": 10}, -1)

    def test_dry_run_cli(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--lat", "51.5074", "--lng", "-0.1278",
             "--month", "2026-10", "--max-results", "5", "--dry-run"],
            capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout)
        self.assertTrue(out["dry_run"])
        self.assertEqual(out["body"], {
            "latitude": 51.5074, "longitude": -0.1278, "month": "2026-10", "maxResults": 5,
        })
        self.assertEqual(out["max_total_charge_usd"], 0.01005)
        self.assertEqual(out["estimated_cost_usd"], 0.01005)
        self.assertNotIn("APIFY_TOKEN=", proc.stdout)
        self.assertNotIn("Bearer ey", proc.stdout)

        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--max-results", "3",
             "--category", "bicycle-theft", "--outcome", "Investigation complete", "--dry-run"],
            capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout)
        self.assertEqual(out["body"], {"latitude": 51.5074, "longitude": -0.1278, "maxResults": 3})
        self.assertEqual(out["max_total_charge_usd"], 0.00605)
        self.assertEqual(out["local_filters"]["category"], "bicycle-theft")
        self.assertEqual(out["local_filters"]["outcome"], "Investigation complete")

    def test_invalid_month_exits_2(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--month", "2026-12-01", "--dry-run"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("YYYY-MM", proc.stderr)

    def test_missing_token_exits_2(self):
        env = {k: v for k, v in os.environ.items() if k != "APIFY_TOKEN"}
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--lat", "51.5074", "--lng", "-0.1278",
             "--max-results", "1"],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("APIFY_TOKEN", proc.stderr)

    def test_local_filters(self):
        rows = [
            {"category": "bicycle-theft", "outcome_category": "Under investigation",
             "street_name": "On or near Boswell Street"},
            {"category": "anti-social-behaviour", "outcome_category": None,
             "street_name": "On or near Further/higher Educational Building"},
            {"category": "other-theft", "outcome_category": "Investigation complete; no suspect identified",
             "street_name": "On or near A302"},
        ]
        self.assertEqual(len(q.local_filters(rows, category="bicycle")), 1)
        self.assertEqual(q.local_filters(rows, category="theft")[0]["category"], "bicycle-theft")
        self.assertEqual(len(q.local_filters(rows, category="theft")), 2)
        self.assertEqual(q.local_filters(rows, outcome="under")[0]["category"], "bicycle-theft")
        self.assertEqual(len(q.local_filters(rows, outcome="investigation")), 2)
        self.assertEqual(q.local_filters(rows, street="boswell")[0]["category"], "bicycle-theft")
        self.assertEqual(len(q.local_filters(rows, street="on or near")), 3)
        self.assertEqual(len(q.local_filters(rows, category="theft", outcome="investigation complete")), 1)
        self.assertEqual(len(q.local_filters(rows, category="theft", outcome="investigation")), 2)
        self.assertEqual(q.local_filters(rows, street="nowhere"), [])
        self.assertEqual(len(q.local_filters(rows)), 3)


class BundleTests(unittest.TestCase):
    def test_snapshot_contract(self):
        snap = json.loads((ROOT / "data" / "actor.json").read_text(encoding="utf-8"))
        self.assertEqual(snap["actor"], "benthepythondev/uk-police-crime-scraper")
        self.assertEqual(snap["store_url"], ACTOR_URL)
        self.assertEqual(snap["actor_id"], "UAXDaf2mWUXlVenwq")
        prices = {e["event"]: e["price_usd"] for e in snap["pricing_events"]}
        self.assertEqual(prices.get("apify-default-dataset-item"), 0.002)
        self.assertEqual(prices.get("apify-actor-start"), 0.00005)

    def test_sample_output(self):
        rows = json.loads(
            (SKILL_DIR / "examples" / "real-sample-output.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["category"], "bicycle-theft")
        self.assertEqual(rows[1]["category"], "anti-social-behaviour")
        required = {"crime_id", "persistent_id", "category", "month", "location_type",
                    "street_id", "street_name", "latitude", "longitude", "context",
                    "outcome_category", "outcome_date", "source_url", "source"}
        for row in rows:
            self.assertEqual(set(row), required)
            self.assertEqual(row["source"], "uk_police")
            self.assertEqual(row["source_url"], "https://data.police.uk/")
            self.assertEqual(row["month"], "2026-10")
            self.assertIsInstance(row["crime_id"], int)
            self.assertIsInstance(row["latitude"], float)
            self.assertIsInstance(row["longitude"], float)
        self.assertEqual(rows[0]["crime_id"], 138369650)
        self.assertEqual(rows[0]["outcome_date"], "2026-10")
        self.assertEqual(rows[0]["street_name"], "On or near Boswell Street")
        self.assertTrue(rows[0]["persistent_id"])
        self.assertIsNone(rows[1]["persistent_id"])
        self.assertIsNone(rows[1]["outcome_category"])
        self.assertIsNone(rows[1]["context"])

    def test_input_example(self):
        inp = json.loads(
            (SKILL_DIR / "examples" / "input-london-crime.json").read_text(encoding="utf-8")
        )
        self.assertEqual(inp, {
            "latitude": 51.5074, "longitude": -0.1278, "month": "2026-10", "maxResults": 3,
        })

    def test_docs_install_and_links(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, llms):
            self.assertIn("npx skills add benthepythondev00/uk-police-crime-scraper-skill", text)
            self.assertIn(ACTOR_URL, text)

    def test_no_prohibited_links_in_bundle(self):
        bad = ("github.io", "stripe.com", "gumroad.com", "rapidapi.com", "paypal.com",
               "api.market", "whop.com")
        for path in ROOT.rglob("*"):
            if not path.is_file() or "tests" in path.parts or path.suffix == ".pyc":
                continue
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            for needle in bad:
                self.assertNotIn(needle, text, f"{needle} in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    unittest.main()
