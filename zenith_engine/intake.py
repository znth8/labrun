"""Local-only, fail-closed Forge envelope receiver for LABRUN.

This module deliberately has no HTTP server, webhook, credential handling, or
remote-dispatch integration. Sender identity is a local acceptance pin, not
cryptographic authentication.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path

from zenith_engine.engine import run_task

SCHEMA_VERSION = 1
RECEIVER_REPOSITORY_ID = "znth8/labrun"
AUTHORIZED_LOCAL_SENDER = "forge.local.acceptance"
CAPABILITY_TASKS = {"research.execute.public_metadata": "research_execute"}
JOB_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$")


class IntakeRejected(ValueError):
    pass


class IdempotencyConflict(IntakeRejected):
    pass


def canonical_bytes(value: dict) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_envelope(envelope: dict) -> tuple[str, str, dict]:
    if not isinstance(envelope, dict) or type(envelope.get("schema_version")) is not int or envelope["schema_version"] != SCHEMA_VERSION:
        raise IntakeRejected("unsupported_schema_version")
    required = {
        "job_id", "sender_identity", "receiver_repository_id", "capability",
        "payload", "idempotency_key",
    }
    if set(envelope) != required | {"schema_version"}:
        raise IntakeRejected("envelope_fields_mismatch")
    job_id = envelope["job_id"]
    if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
        raise IntakeRejected("invalid_job_id")
    if not isinstance(envelope["sender_identity"], str) or envelope["sender_identity"] != AUTHORIZED_LOCAL_SENDER:
        raise IntakeRejected("sender_identity_not_authorized")
    if not isinstance(envelope["receiver_repository_id"], str) or envelope["receiver_repository_id"] != RECEIVER_REPOSITORY_ID:
        raise IntakeRejected("receiver_repository_mismatch")
    capability = envelope["capability"]
    if not isinstance(capability, str) or capability not in CAPABILITY_TASKS:
        raise IntakeRejected("capability_not_supported")
    key = envelope["idempotency_key"]
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{16,128}", key):
        raise IntakeRejected("invalid_idempotency_key")
    payload = envelope["payload"]
    if not isinstance(payload, dict) or set(payload) != {"schema_version", "task_type", "inputs"}:
        raise IntakeRejected("invalid_payload_shape")
    if type(payload["schema_version"]) is not int or payload["schema_version"] != 1 or payload["task_type"] != CAPABILITY_TASKS[capability]:
        raise IntakeRejected("payload_capability_mismatch")
    inputs = payload["inputs"]
    if not isinstance(inputs, dict) or set(inputs) - {"topic", "scope", "questions"}:
        raise IntakeRejected("invalid_research_inputs")
    topic = inputs.get("topic")
    if not isinstance(topic, str) or not topic.strip() or len(topic) > 240:
        raise IntakeRejected("invalid_topic")
    if inputs.get("scope", "public") != "public":
        raise IntakeRejected("public_scope_required")
    questions = inputs.get("questions", [])
    if not isinstance(questions, list) or len(questions) > 12 or any(not isinstance(q, str) or len(q) > 240 for q in questions):
        raise IntakeRejected("invalid_questions")
    return job_id, key, payload


class LocalIntakeReceiver:
    """Persistent local receiver. One SQLite row reserves each idempotency key."""

    def __init__(self, workspace: Path, ledger_path: Path):
        self.workspace = Path(workspace).resolve()
        self.ledger_path = Path(ledger_path).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    idempotency_key TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL UNIQUE,
                    request_sha256 TEXT NOT NULL,
                    status TEXT NOT NULL,
                    receipt_json TEXT NOT NULL
                )
            """)

    def _connect(self):
        db = sqlite3.connect(self.ledger_path, timeout=10)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL")
        return db

    def _path(self, relative: str) -> Path:
        candidate = (self.workspace / relative).resolve()
        if candidate != self.workspace and self.workspace not in candidate.parents:
            raise IntakeRejected("artifact_path_escape")
        return candidate

    def submit(self, envelope: dict) -> dict:
        job_id, key, payload = validate_envelope(envelope)
        request_hash = sha256(canonical_bytes(envelope))
        task_path = self._path(f"artifacts/intake/tasks/{job_id}.json")
        result_path = self._path(f"artifacts/intake/results/{job_id}.json")
        task_output = self._path(f"artifacts/runs/{job_id}.json")

        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT request_sha256,status,receipt_json FROM jobs WHERE idempotency_key=?",
                (key,),
            ).fetchone()
            if existing:
                if existing[0] != request_hash:
                    raise IdempotencyConflict("idempotency_key_reused_with_different_request")
                receipt = json.loads(existing[2])
                receipt["duplicate"] = True
                receipt["execution_status"] = existing[1]
                return receipt
            if db.execute("SELECT 1 FROM jobs WHERE job_id=?", (job_id,)).fetchone():
                raise IdempotencyConflict("job_id_already_used")
            receipt = {
                "schema_version": 1, "job_id": job_id,
                "sender_identity": envelope["sender_identity"],
                "receiver_repository_id": RECEIVER_REPOSITORY_ID,
                "accepted": True, "execution_status": "accepted",
                "idempotency_key": key, "duplicate": False,
            }
            db.execute(
                "INSERT INTO jobs VALUES (?,?,?,?,?)",
                (key, job_id, request_hash, "accepted", json.dumps(receipt, sort_keys=True)),
            )

        task_path.parent.mkdir(parents=True, exist_ok=True)
        task_output.parent.mkdir(parents=True, exist_ok=True)
        task_doc = {
            "schema_version": 1, "task_id": job_id,
            "task_type": payload["task_type"], "inputs": payload["inputs"],
        }
        task_path.write_text(json.dumps(task_doc, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        try:
            with self._connect() as db:
                db.execute("UPDATE jobs SET status='running' WHERE idempotency_key=?", (key,))
            runtime_result = run_task(task_path, self.workspace)
            artifact_bytes = task_output.read_bytes()
            artifact_hash = sha256(artifact_bytes)
            if runtime_result.get("sha256") != artifact_hash:
                raise RuntimeError("runtime_output_digest_mismatch")
            manifest = {
                "schema_version": 1, "artifact_type": "labrun-job-result",
                "job_id": job_id, "repository_id": RECEIVER_REPOSITORY_ID,
                "files": [{
                    "path": str(task_output.relative_to(self.workspace)),
                    "size_bytes": len(artifact_bytes), "sha256": artifact_hash,
                }],
            }
            result = {
                "schema_version": 1, "job_id": job_id,
                "accepted": True, "execution_status": "completed",
                "runtime": runtime_result, "artifact_manifest": manifest,
                "artifact_sha256": artifact_hash,
                "result_reference": str(result_path.relative_to(self.workspace)),
                "provenance": {
                    "runtime": "zenith_engine.engine.run_task",
                    "task_type": payload["task_type"],
                    "external_intake_enabled": False,
                    "transport": "local-only",
                },
            }
            result_bytes = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2).encode() + b"\n"
            result_path.parent.mkdir(parents=True, exist_ok=True)
            result_path.write_bytes(result_bytes)
            readback = json.loads(result_path.read_text(encoding="utf-8"))
            stored = self._path(readback["artifact_manifest"]["files"][0]["path"]).read_bytes()
            if sha256(stored) != readback["artifact_sha256"]:
                raise RuntimeError("artifact_readback_digest_mismatch")
            receipt = {
                "schema_version": 1, "job_id": job_id,
                "accepted": True, "execution_status": "completed",
                "result_reference": result["result_reference"],
                "result_sha256": sha256(result_bytes),
                "artifact_sha256": artifact_hash, "duplicate": False,
            }
            with self._connect() as db:
                db.execute(
                    "UPDATE jobs SET status='completed',receipt_json=? WHERE idempotency_key=?",
                    (json.dumps(receipt, sort_keys=True), key),
                )
            return receipt
        except Exception as exc:
            failed = {
                "schema_version": 1, "job_id": job_id, "accepted": True,
                "execution_status": "failed", "error_type": type(exc).__name__,
                "retry_policy": "manual_new_job_id_required",
            }
            with self._connect() as db:
                db.execute(
                    "UPDATE jobs SET status='failed',receipt_json=? WHERE idempotency_key=?",
                    (json.dumps(failed, sort_keys=True), key),
                )
            raise

    def read_result(self, result_reference: str) -> dict:
        path = self._path(result_reference)
        if not path.is_file():
            raise FileNotFoundError("result_reference_not_found")
        return json.loads(path.read_text(encoding="utf-8"))
