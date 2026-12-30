import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / ".research" / "research-profile.json"


class ResearchProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = json.loads(PROFILE.read_text(encoding="utf-8"))

    def test_primary_domains_are_unique_machine_identifiers(self):
        domains = self.profile["primary_domains"]
        self.assertTrue(domains)
        self.assertEqual(len(domains), len(set(domains)))
        for domain in domains:
            self.assertRegex(domain, re.compile(r"^[a-z][a-z0-9_]*$"))

    def test_subject_areas_are_not_mislabelled_as_primary_ownership(self):
        domains = set(self.profile["primary_domains"])
        subjects = self.profile["subject_areas"]
        self.assertTrue(subjects)
        self.assertEqual(len(subjects), len(set(subjects)))
        self.assertTrue(domains.isdisjoint(subjects))

    def test_ownership_contract_separates_lead_and_non_lead_work(self):
        contract = self.profile["ownership_contract"]
        self.assertTrue(contract["owns"])
        self.assertTrue(contract["does_not_own"])
        self.assertTrue(contract["collaboration_rule"])
        self.assertEqual(len(contract["owns"]), len(set(contract["owns"])))
        self.assertEqual(len(contract["does_not_own"]), len(set(contract["does_not_own"])))

    def test_supporting_methods_are_unique(self):
        methods = self.profile["supporting_methods"]
        self.assertTrue(methods)
        self.assertEqual(len(methods), len(set(methods)))


if __name__ == "__main__":
    unittest.main()
