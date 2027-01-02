import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from zenith_engine import tasks
from zenith_engine.intake import (
    AUTHORIZED_LOCAL_SENDER, LocalIntakeReceiver, IntakeRejected,
    IdempotencyConflict,
)


def envelope(job_id="local-job-001", key="idempotency-key-0001"):
    return {
        "schema_version": 1,
        "job_id": job_id,
        "sender_identity": AUTHORIZED_LOCAL_SENDER,
        "receiver_repository_id": "znth8/labrun",
        "capability": "research.execute.public_metadata",
        "idempotency_key": key,
        "payload": {
            "schema_version": 1,
            "task_type": "research_execute",
            "inputs": {"topic": "reproducibility", "scope": "public", "questions": []},
        },
    }


class LocalIntakeAcceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.workspace = self.root / "workspace"
        self.ledger = self.root / "state" / "jobs.sqlite3"
        self.receiver = LocalIntakeReceiver(self.workspace, self.ledger)
        self.crossref = [{"provider":"Crossref","title":"Example","url":"https://doi.org/10.1234/example","matched_query":"reproducibility"}]
        self.wikipedia = [{"provider":"Wikipedia","title":"Example page","url":"https://en.wikipedia.org/wiki/Example","matched_query":"reproducibility"}]

    def tearDown(self):
        self.temp.cleanup()

    def run_job(self, item):
        with patch.object(tasks, "_crossref", return_value=self.crossref), patch.object(tasks, "_wikipedia", return_value=self.wikipedia):
            return self.receiver.submit(item)

    def test_accepts_executes_persists_and_reads_back_runtime_artifact(self):
        receipt = self.run_job(envelope())
        self.assertTrue(receipt["accepted"])
        self.assertEqual(receipt["execution_status"], "completed")
        result = self.receiver.read_result(receipt["result_reference"])
        self.assertEqual(result["execution_status"], "completed")
        self.assertEqual(result["artifact_sha256"], receipt["artifact_sha256"])
        artifact = self.workspace / result["artifact_manifest"]["files"][0]["path"]
        self.assertEqual(hashlib.sha256(artifact.read_bytes()).hexdigest(), result["artifact_sha256"])

    def test_wrong_sender_is_rejected(self):
        item = envelope()
        item["sender_identity"] = "untrusted.sender"
        with self.assertRaisesRegex(IntakeRejected, "sender_identity_not_authorized"):
            self.receiver.submit(item)

    def test_wrong_receiver_is_rejected(self):
        item = envelope()
        item["receiver_repository_id"] = "other/repository"
        with self.assertRaisesRegex(IntakeRejected, "receiver_repository_mismatch"):
            self.receiver.submit(item)

    def test_invalid_payload_is_rejected(self):
        item = envelope()
        item["payload"]["inputs"]["topic"] = ""
        with self.assertRaisesRegex(IntakeRejected, "invalid_topic"):
            self.receiver.submit(item)

    def test_duplicate_after_receiver_restart_does_not_execute_twice(self):
        from unittest.mock import Mock
        crossref = Mock(return_value=self.crossref)
        wikipedia = Mock(return_value=self.wikipedia)
        with patch.object(tasks, "_crossref", crossref), patch.object(tasks, "_wikipedia", wikipedia):
            first = self.receiver.submit(envelope())
            restarted = LocalIntakeReceiver(self.workspace, self.ledger)
            second = restarted.submit(envelope())
        self.assertFalse(first["duplicate"])
        self.assertTrue(second["duplicate"])
        self.assertEqual(first["artifact_sha256"], second["artifact_sha256"])
        crossref.assert_called_once()
        wikipedia.assert_called_once()

    def test_idempotency_key_cannot_be_rebound_to_changed_payload(self):
        self.run_job(envelope())
        changed = envelope()
        changed["payload"]["inputs"]["topic"] = "different topic"
        with self.assertRaisesRegex(IdempotencyConflict, "idempotency_key_reused"):
            self.receiver.submit(changed)

    def test_unsupported_capability_is_rejected(self):
        item = envelope()
        item["capability"] = "repository.admin"
        with self.assertRaisesRegex(IntakeRejected, "capability_not_supported"):
            self.receiver.submit(item)

    def test_boolean_schema_version_is_rejected(self):
        item = envelope()
        item["schema_version"] = True
        with self.assertRaisesRegex(IntakeRejected, "unsupported_schema_version"):
            self.receiver.submit(item)


if __name__ == "__main__":
    unittest.main()
