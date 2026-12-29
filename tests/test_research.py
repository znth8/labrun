import tempfile
import json
import zipfile
import hashlib
import urllib.request
import unittest
from pathlib import Path
from unittest.mock import patch

from zenith_engine import tasks


class ResearchTests(unittest.TestCase):
    def test_plan_deduplicates_and_bounds_queries(self):
        plan = tasks.research_plan({
            "topic": "  Open source research  ",
            "questions": ["Evidence provenance", "open source research", "Question 3", "Question 4"]
        }, Path("."))
        self.assertEqual(plan["queries"], ["Open source research", "Evidence provenance", "Question 3"])
        self.assertFalse(plan["network_used"])

    def test_plan_rejects_private_scope(self):
        with self.assertRaises(ValueError):
            tasks.research_plan({"topic": "x", "scope": "private"}, Path("."))

    @patch("zenith_engine.tasks.time.sleep", return_value=None)
    @patch("zenith_engine.tasks._wikipedia")
    @patch("zenith_engine.tasks._crossref")
    def test_execute_collects_and_deduplicates_evidence(self, crossref, wiki, _sleep):
        crossref.side_effect = [
            [{"provider":"Crossref","title":"Paper A","url":"https://doi.org/10/a"}],
            [{"provider":"Crossref","title":"Paper B","url":"https://doi.org/10/b"}]
        ]
        wiki.side_effect = [
            [{"provider":"Wikipedia","title":"Topic A","url":"https://en.wikipedia.org/wiki/A"}],
            [{"provider":"Wikipedia","title":"Duplicate A","url":"https://doi.org/10/a"}]
        ]
        result = tasks.research_execute({
            "topic":"topic", "questions":["question"]
        }, Path("."))
        self.assertEqual(result["evidence_count"], 3)
        self.assertEqual(result["provider_record_counts"], {"Crossref":2,"Wikipedia":1})
        self.assertEqual(len(result["evidence_sha256"]), 64)
        self.assertTrue(result["network_used"])
        self.assertEqual(crossref.call_count, 2)
        self.assertEqual(wiki.call_count, 2)

    def test_execute_rejects_synthetic_scope(self):
        with self.assertRaises(ValueError):
            tasks.research_execute({"topic":"fixture","scope":"synthetic"}, Path("."))

    def test_experiment_is_deterministic_and_bounded(self):
        first = tasks.experiment({"text":"Alpha beta alpha"}, Path("."))
        second = tasks.experiment({"text":"Alpha beta alpha"}, Path("."))
        self.assertEqual(first, second)
        self.assertEqual(first["word_count"], 3)
        self.assertEqual(first["top_terms"][0], {"term":"alpha","count":2})
        self.assertEqual(len(first["input_sha256"]), 64)
        self.assertFalse(first["network_used"])


    def test_package_artifact_creates_manifest_and_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "artifacts/runs/research-1.json"
            source.parent.mkdir(parents=True)
            source.write_text(json.dumps({
                "schema_version": 1, "task_id": "research-1",
                "task_type": "research_execute", "status": "completed",
                "result": {"evidence": [
                    {"url": "https://doi.org/10.1234/example", "provider": "Crossref", "license_urls": ["https://creativecommons.org/licenses/by/4.0/"]},
                    {"url": "https://en.wikipedia.org/wiki/Example"}
                ], "provider_record_counts": {"Crossref": 1, "Wikipedia": 1},
                "evidence_sha256": "a" * 64}
            }), encoding="utf-8")
            result = tasks.package_artifact({
                "source": "artifacts/runs/research-1.json",
                "artifact_id": "labrun-test-artifact",
                "version": "0.1.0",
                "license_note": "Review source licenses before redistribution"
            }, root)
            archive = root / result["archive"]
            manifest_path = root / result["manifest"]
            self.assertTrue(archive.is_file())
            self.assertEqual(len(result["archive_sha256"]), 64)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["redistribution_status"], "review_required")
            stored_manifest_digest = manifest.pop("manifest_sha256")
            canonical_manifest = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
            self.assertEqual(hashlib.sha256(canonical_manifest).hexdigest(), stored_manifest_digest)
            self.assertEqual(len(manifest["provenance_urls"]), 2)
            self.assertEqual(len(manifest["source_license_records"]), 2)
            self.assertEqual(manifest["source_license_records"][0]["license_urls"], ["https://creativecommons.org/licenses/by/4.0/"])
            with zipfile.ZipFile(archive) as bundle:
                self.assertEqual(set(bundle.namelist()), {"research-result.json", "MANIFEST.json"})
                self.assertEqual(json.loads(bundle.read("MANIFEST.json"))["artifact_id"], "labrun-test-artifact")

    def test_package_artifact_rejects_bad_version_and_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "artifacts/runs/research-1.json"
            source.parent.mkdir(parents=True)
            source.write_text(json.dumps({
                "task_id": "research-1", "task_type": "research_execute",
                "status": "completed", "result": {"evidence": []}
            }), encoding="utf-8")
            base = {"source": "artifacts/runs/research-1.json",
                    "artifact_id": "labrun-test-artifact",
                    "license_note": "Review before redistribution"}
            with self.assertRaises(ValueError):
                tasks.package_artifact({**base, "version": "latest"}, root)
            tasks.package_artifact({**base, "version": "0.1.0"}, root)
            with self.assertRaises(FileExistsError):
                tasks.package_artifact({**base, "version": "0.1.0"}, root)

    def test_provider_redirect_must_remain_on_exact_https_host(self):
        handler = tasks._SameHostRedirect("api.crossref.org")
        request = urllib.request.Request("https://api.crossref.org/works")
        redirected = handler.redirect_request(request, None, 302, "Found", {}, "https://api.crossref.org/other")
        self.assertIsNotNone(redirected)
        with self.assertRaises(ValueError):
            handler.redirect_request(request, None, 302, "Found", {}, "https://attacker.example/collect")
        with self.assertRaises(ValueError):
            handler.redirect_request(request, None, 302, "Found", {}, "http://api.crossref.org/other")

    def test_experiment_rejects_unknown_algorithm(self):
        with self.assertRaises(ValueError):
            tasks.experiment({"kind":"run-arbitrary-code","text":"x"}, Path("."))


if __name__ == "__main__":
    unittest.main()
