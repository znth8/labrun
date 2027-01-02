import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from zenith_engine.forge_open_receiver import (
    _canonical,
    _object_without_duplicate_keys,
    validate_ci_context,
    validate_request,
)


def make_request(now=None):
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    issued = current - timedelta(minutes=1)
    expires = current + timedelta(hours=1)
    request = {
        "schema_version": "forge.open-job.v1",
        "job_id": "job_20270102_labrun_001",
        "correlation_id": "corr_20270102_forge_001",
        "source": {
            "repository": "nzdig/FORGE",
            "repository_id": 1506367773,
            "ref": "main",
            "commit_sha": "9844fe67eb5bbb95ff04ca4f7a1da10130558149",
        },
        "receiver": {
            "repository": "znth8/labrun",
            "repository_id": 1515991158,
        },
        "capability": {
            "id": "research.execute.public_metadata",
            "contract_version": "1.0.0",
        },
        "payload": {
            "task_type": "research_execute",
            "data_classification": "PUBLIC",
            "cost_ceiling_idr": 0,
            "inputs": {
                "topic": "artifact provenance and reproducible software workflows",
                "scope": "public",
                "questions": [
                    "How do software teams verify artifact integrity in CI?",
                    "Which public practices improve reproducibility?",
                ],
            },
        },
        "issued_at": issued.isoformat().replace("+00:00", "Z"),
        "expires_at": expires.isoformat().replace("+00:00", "Z"),
    }
    request["idempotency_key"] = hashlib.sha256(_canonical(request)).hexdigest()
    return request


class ForgeOpenReceiverContractTests(unittest.TestCase):
    def test_valid_public_research_job_is_accepted(self):
        request = make_request()
        self.assertEqual(validate_request(request), request)

    def test_idempotency_key_binds_the_complete_payload(self):
        request = make_request()
        request["payload"]["inputs"]["topic"] = "changed topic"
        with self.assertRaisesRegex(ValueError, "idempotency_key_mismatch"):
            validate_request(request)

    def test_wrong_receiver_repository_is_rejected(self):
        request = make_request()
        request["receiver"]["repository"] = "znth8/Runner"
        request["idempotency_key"] = hashlib.sha256(
            _canonical({key: value for key, value in request.items() if key != "idempotency_key"})
        ).hexdigest()
        with self.assertRaisesRegex(ValueError, "receiver_identity_mismatch"):
            validate_request(request)

    def test_non_public_scope_and_nonzero_cost_are_rejected(self):
        request = make_request()
        request["payload"]["data_classification"] = "INTERNAL"
        request["idempotency_key"] = hashlib.sha256(
            _canonical({key: value for key, value in request.items() if key != "idempotency_key"})
        ).hexdigest()
        with self.assertRaisesRegex(ValueError, "payload_scope_not_supported"):
            validate_request(request)

    def test_unknown_capability_is_rejected(self):
        request = make_request()
        request["capability"]["id"] = "runner.project.build"
        request["idempotency_key"] = hashlib.sha256(
            _canonical({key: value for key, value in request.items() if key != "idempotency_key"})
        ).hexdigest()
        with self.assertRaisesRegex(ValueError, "capability_not_supported"):
            validate_request(request)

    def test_expired_job_is_rejected(self):
        current = datetime.now(timezone.utc)
        request = make_request(current - timedelta(days=2))
        with self.assertRaisesRegex(ValueError, "request_expired"):
            validate_request(request)

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate_json_key"):
            json.loads('{"job_id":"a","job_id":"b"}', object_pairs_hook=_object_without_duplicate_keys)

    def test_github_context_accepts_only_owner_first_push_of_job_branch(self):
        request = make_request()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "LABRUN test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "labrun-test@example.invalid"], cwd=root, check=True)
            (root / "README.md").write_text("base\n", encoding="utf-8")
            subprocess.run(["git", "add", "README.md"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "base"], cwd=root, check=True)
            before = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
            request_path = root / "requests" / ("forge-job-" + request["job_id"] + ".json")
            request_path.parent.mkdir()
            request_path.write_text(json.dumps(request), encoding="utf-8")
            subprocess.run(["git", "add", str(request_path)], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "add request"], cwd=root, check=True)
            after = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
            environment = {
                "GITHUB_ACTOR_ID": "194587145",
                "GITHUB_ACTOR": "znth8",
                "GITHUB_REPOSITORY": "znth8/labrun",
                "GITHUB_EVENT_NAME": "push",
                "GITHUB_REF_NAME": "open-receiver/" + request["job_id"],
                "GITHUB_RUN_ATTEMPT": "1",
                "GITHUB_RUN_ID": "123456",
                "GITHUB_RUN_NUMBER": "1",
                "GITHUB_SHA": after,
                "FORGE_OPEN_EVENT_BEFORE": before,
            }
            with patch.dict(os.environ, environment, clear=False):
                context = validate_ci_context(request, request_path, root)
            self.assertEqual(context["actor_id"], "194587145")
            self.assertEqual(context["commit_sha"], after)

            replay_environment = dict(environment)
            replay_environment["FORGE_OPEN_EVENT_BEFORE"] = after
            with patch.dict(os.environ, replay_environment, clear=False):
                with self.assertRaisesRegex(ValueError, "request_replay_rejected"):
                    validate_ci_context(request, request_path, root)


    def test_github_app_actor_is_accepted_only_when_owner_configures_the_exact_actor_id(self):
        request = make_request()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "LABRUN test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "labrun-test@example.invalid"], cwd=root, check=True)
            (root / "README.md").write_text("base\\n", encoding="utf-8")
            subprocess.run(["git", "add", "README.md"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "base"], cwd=root, check=True)
            before = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
            request_path = root / "requests" / ("forge-job-" + request["job_id"] + ".json")
            request_path.parent.mkdir()
            request_path.write_text(json.dumps(request), encoding="utf-8")
            subprocess.run(["git", "add", str(request_path)], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "add request"], cwd=root, check=True)
            after = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
            environment = {
                "GITHUB_ACTOR_ID": "999888777",
                "GITHUB_ACTOR": "forge-open-app[bot]",
                "GITHUB_REPOSITORY": "znth8/labrun",
                "GITHUB_EVENT_NAME": "push",
                "GITHUB_REF_NAME": "open-receiver/" + request["job_id"],
                "GITHUB_RUN_ATTEMPT": "1",
                "GITHUB_RUN_ID": "123457",
                "GITHUB_RUN_NUMBER": "2",
                "GITHUB_SHA": after,
                "FORGE_OPEN_EVENT_BEFORE": before,
                "FORGE_OPEN_APP_ACTOR_ID": "999888777",
            }
            with patch.dict(os.environ, environment, clear=False):
                context = validate_ci_context(request, request_path, root)
            self.assertEqual(context["auth_method"], "github_app_installation_token")
            self.assertEqual(context["actor_id"], "999888777")

            environment["FORGE_OPEN_APP_ACTOR_ID"] = "123"
            with patch.dict(os.environ, environment, clear=False):
                with self.assertRaisesRegex(ValueError, "github_actor_not_authorized"):
                    validate_ci_context(request, request_path, root)

    def test_wrong_github_actor_is_rejected(self):
        request = make_request()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            request_path = root / "requests" / ("forge-job-" + request["job_id"] + ".json")
            request_path.parent.mkdir()
            request_path.write_text(json.dumps(request), encoding="utf-8")
            env = {
                "GITHUB_ACTOR_ID": "123",
                "GITHUB_ACTOR": "untrusted",
                "GITHUB_REPOSITORY": "znth8/labrun",
                "GITHUB_EVENT_NAME": "push",
                "GITHUB_REF_NAME": "open-receiver/" + request["job_id"],
                "GITHUB_RUN_ATTEMPT": "1",
                "GITHUB_RUN_ID": "123456",
                "GITHUB_RUN_NUMBER": "1",
                "GITHUB_SHA": "a" * 40,
                "GITHUB_EVENT_BEFORE": "b" * 40,
            }
            with patch.dict(os.environ, env, clear=False):
                with self.assertRaisesRegex(ValueError, "github_actor_not_authorized"):
                    validate_ci_context(request, request_path, root)


if __name__ == "__main__":
    unittest.main()
