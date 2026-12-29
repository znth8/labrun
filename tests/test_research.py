import tempfile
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

    def test_experiment_rejects_unknown_algorithm(self):
        with self.assertRaises(ValueError):
            tasks.experiment({"kind":"run-arbitrary-code","text":"x"}, Path("."))


if __name__ == "__main__":
    unittest.main()
