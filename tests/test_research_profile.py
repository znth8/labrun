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

    def test_artifact_production_is_shared_not_domain_owned(self):
        shared = self.profile["shared_capabilities"]
        self.assertIn("artifact_creation_and_packaging", shared)
        self.assertIn("sha256_integrity_manifest_generation", shared)
        self.assertNotIn("artifact_creation_and_packaging", self.profile["primary_domains"])

    def test_routing_keeps_compute_local_and_integrations_unclaimed(self):
        rules = self.profile["routing_rules"]
        self.assertEqual(
            rules["primary_owner_selection"],
            "research_task_method_and_deliverable_not_academic_subject_name",
        )
        self.assertTrue(rules["execution_boundary"].startswith("each_repository_executes_only_its_own"))
        self.assertEqual(rules["factory_integration_status"], "not_connected_or_runtime_verified")
        self.assertEqual(rules["kit_integration_status"], "not_connected_or_runtime_verified")


if __name__ == "__main__":
    unittest.main()
