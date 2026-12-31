import json
from pathlib import Path
import tempfile
import unittest

from labrun_research.engine import ResearchValidationError, build_package, validate_record


def record():
    return {
        "schema_version": "1.0",
        "research_id": "review-001",
        "title": "Example review",
        "research_question": "What is known about reproducibility?",
        "domains": ["research_methods"],
        "method": "scoping_review",
        "method_notes": ["Public sources supplied by the researcher."],
        "sources": [{
            "id": "S1", "title": "Example source",
            "url": "https://example.org/paper", "type": "paper",
            "accessed_at": "2026-12-30", "publication_year": 2024,
            "publisher": "Example publisher", "license": "unspecified",
            "summary": "An illustrative source."
        }],
        "findings": [{
            "id": "F1", "statement": "A traceable finding.",
            "source_ids": ["S1"], "confidence": "medium",
            "limitations": "Single source."
        }],
        "research_gaps": ["Independent replication is still needed."],
        "limitations": ["Synthetic test record."],
        "status": "draft",
    }


class LABRUNResearchTests(unittest.TestCase):
    def test_valid_record_normalizes_and_preserves_source_links(self):
        result = validate_record(record())
        self.assertEqual(result["research_id"], "review-001")
        self.assertEqual(result["findings"][0]["source_ids"], ["S1"])

    def test_unknown_source_reference_fails(self):
        data = record()
        data["findings"][0]["source_ids"] = ["MISSING"]
        with self.assertRaisesRegex(ResearchValidationError, "unresolved_sources"):
            validate_record(data)

    def test_http_source_is_rejected(self):
        data = record()
        data["sources"][0]["url"] = "http://example.org/paper"
        with self.assertRaisesRegex(ResearchValidationError, "must_be_https"):
            validate_record(data)

    def test_duplicate_source_ids_are_rejected(self):
        data = record()
        data["sources"].append(dict(data["sources"][0]))
        with self.assertRaisesRegex(ResearchValidationError, "duplicate"):
            validate_record(data)

    def test_embedded_credentials_in_source_url_are_rejected(self):
        data = record()
        data["sources"][0]["url"] = "https://user:secret@example.org/paper"
        with self.assertRaisesRegex(ResearchValidationError, "must_be_https"):
            validate_record(data)

    def test_oversized_text_field_is_rejected(self):
        from labrun_research.engine import MAX_FIELD_CHARS
        data = record()
        data["title"] = "x" * (MAX_FIELD_CHARS + 1)
        with self.assertRaisesRegex(ResearchValidationError, "title_too_long"):
            validate_record(data)

    def test_non_string_source_metadata_is_rejected(self):
        data = record()
        data["sources"][0]["publisher"] = {"name": "not a string"}
        with self.assertRaisesRegex(ResearchValidationError, "publisher_must_be_string"):
            validate_record(data)

    def test_invalid_review_method_is_rejected(self):
        data = record()
        data["method"] = "guessing"
        with self.assertRaisesRegex(ResearchValidationError, "method_unsupported"):
            validate_record(data)

    def test_package_has_report_record_and_checksummed_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "package"
            result = build_package(record(), target)
            self.assertEqual(result["file_count"], 2)
            manifest = json.loads((target / "ARTIFACT_MANIFEST.json").read_text())
            self.assertEqual(manifest["artifact_type"], "cross-disciplinary-evidence-review")
            self.assertEqual({item["path"] for item in manifest["files"]},
                             {"research-record.json", "research-report.md"})
            report = (target / "research-report.md").read_text()
            self.assertIn("[S1]", report)
            self.assertIn("Interpretation note", report)

    def test_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "package"
            target.mkdir()
            with self.assertRaises(FileExistsError):
                build_package(record(), target)


if __name__ == "__main__":
    unittest.main()
