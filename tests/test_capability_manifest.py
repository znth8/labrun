import json
import unittest
from pathlib import Path

MANIFEST = json.loads((Path(__file__).resolve().parents[1] / "capability.json").read_text(encoding="utf-8"))

class CapabilityManifestTests(unittest.TestCase):
    def test_public_local_boundary(self):
        self.assertEqual(MANIFEST["schema_version"], "1.0")
        self.assertEqual(MANIFEST["repository"], "znth8/labrun")
        self.assertEqual(MANIFEST["visibility"], "public")
        self.assertEqual(MANIFEST["execution_scope"], "repository_local")
        self.assertFalse(MANIFEST["external_intake_enabled"])
        self.assertFalse(MANIFEST["security"]["private_source_access"])
        self.assertFalse(MANIFEST["security"]["remote_dispatch"])

    def test_manifest_only_declares_evidenced_capabilities(self):
        entries = MANIFEST["capabilities"]
        self.assertTrue(entries)
        ids = [entry["id"] for entry in entries]
        self.assertEqual(len(ids), len(set(ids)))
        for entry in entries:
            self.assertTrue(entry["description"])
            self.assertTrue(entry["evidence"])
            self.assertIn("native", entry["service_modes"])
            self.assertIn("universal", entry["service_modes"])

if __name__ == "__main__":
    unittest.main()
