"""Owner-authorized, branch-scoped FORGE job receiver for LABRUN.

This adapter accepts only bounded PUBLIC research requests committed to a
unique request branch by the LABRUN repository owner. It reuses LABRUN's
existing task engine and package_artifact handler. It does not create a
network endpoint, use credentials, or grant cross-repository compute access.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MAX_REQUEST_BYTES = 64 * 1024
EXPECTED_ACTOR_ID = "194587145"
EXPECTED_ACTOR = "znth8"
SOURCE_REPOSITORY = "nzdig/FORGE"
SOURCE_REPOSITORY_ID = 1506367773
RECEIVER_REPOSITORY = "znth8/labrun"
RECEIVER_REPOSITORY_ID = 1515991158
CAPABILITY_ID = "research.execute.public_metadata"
CONTRACT_VERSION = "1.0.0"
JOB_ID_RE = re.compile(r"^job_[a-z0-9_]{8,48}$")
CORRELATION_RE = re.compile(r"^corr_[a-z0-9_]{8,48}$")
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
SHA1_RE = re.compile(r"^[a-f0-9]{40}$")
TASK_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
SECRET_VALUE_RE = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)",
    re.IGNORECASE,
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _object_without_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key")
        result[key] = value
    return result


def _reject_constant(_value):
    raise ValueError("non_finite_json_number")


def load_request(path: Path) -> tuple[dict, str]:
    if path.is_symlink() or not path.is_file():
        raise ValueError("request_file_must_be_regular")
    raw = path.read_bytes()
    if len(raw) > MAX_REQUEST_BYTES:
        raise ValueError("request_size_limit_exceeded")
    try:
        request = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_object_without_duplicate_keys,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("request_json_invalid") from exc
    if not isinstance(request, dict):
        raise ValueError("request_root_must_be_object")
    validate_request(request)
    return request, _sha256(_canonical(request))


def _parse_timestamp(value: str, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(field + "_invalid")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(field + "_invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(field + "_timezone_required")
    return parsed.astimezone(timezone.utc)


def _contains_secret(value: Any) -> bool:
    if isinstance(value, str):
        return bool(SECRET_VALUE_RE.search(value))
    if isinstance(value, list):
        return any(_contains_secret(item) for item in value)
    if isinstance(value, dict):
        return any(_contains_secret(key) or _contains_secret(item) for key, item in value.items())
    return False


def validate_request(request: dict, *, now: datetime | None = None) -> dict:
    expected = {
        "schema_version", "job_id", "correlation_id", "idempotency_key",
        "source", "receiver", "capability", "payload", "issued_at", "expires_at",
    }
    if set(request) != expected:
        raise ValueError("request_fields_invalid")
    if request.get("schema_version") != "forge.open-job.v1":
        raise ValueError("contract_version_unsupported")
    job_id = request.get("job_id")
    if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
        raise ValueError("job_id_invalid")
    correlation_id = request.get("correlation_id")
    if not isinstance(correlation_id, str) or not CORRELATION_RE.fullmatch(correlation_id):
        raise ValueError("correlation_id_invalid")

    source = request.get("source")
    if not isinstance(source, dict) or set(source) != {"repository", "repository_id", "ref", "commit_sha"}:
        raise ValueError("source_identity_invalid")
    if (
        source.get("repository") != SOURCE_REPOSITORY
        or source.get("repository_id") != SOURCE_REPOSITORY_ID
        or source.get("ref") != "main"
        or not isinstance(source.get("commit_sha"), str)
        or not SHA1_RE.fullmatch(source["commit_sha"])
    ):
        raise ValueError("source_identity_mismatch")

    receiver = request.get("receiver")
    if not isinstance(receiver, dict) or set(receiver) != {"repository", "repository_id"}:
        raise ValueError("receiver_identity_invalid")
    if (
        receiver.get("repository") != RECEIVER_REPOSITORY
        or receiver.get("repository_id") != RECEIVER_REPOSITORY_ID
    ):
        raise ValueError("receiver_identity_mismatch")

    capability = request.get("capability")
    if not isinstance(capability, dict) or set(capability) != {"id", "contract_version"}:
        raise ValueError("capability_invalid")
    if capability != {"id": CAPABILITY_ID, "contract_version": CONTRACT_VERSION}:
        raise ValueError("capability_not_supported")

    payload = request.get("payload")
    if not isinstance(payload, dict) or set(payload) != {
        "task_type", "data_classification", "cost_ceiling_idr", "inputs"
    }:
        raise ValueError("payload_fields_invalid")
    if (
        payload.get("task_type") != "research_execute"
        or payload.get("data_classification") != "PUBLIC"
        or payload.get("cost_ceiling_idr") != 0
    ):
        raise ValueError("payload_scope_not_supported")
    inputs = payload.get("inputs")
    if not isinstance(inputs, dict) or set(inputs) != {"topic", "scope", "questions"}:
        raise ValueError("task_inputs_invalid")
    topic = inputs.get("topic")
    questions = inputs.get("questions")
    if not isinstance(topic, str) or not topic.strip() or len(topic) > 240:
        raise ValueError("topic_invalid")
    if inputs.get("scope") != "public":
        raise ValueError("only_public_scope_is_accepted")
    if (
        not isinstance(questions, list) or not 1 <= len(questions) <= 12
        or any(not isinstance(item, str) or not item.strip() or len(item) > 240 for item in questions)
    ):
        raise ValueError("questions_invalid")

    if _contains_secret(request):
        raise ValueError("secret_like_value_rejected")

    issued = _parse_timestamp(request.get("issued_at"), "issued_at")
    expires = _parse_timestamp(request.get("expires_at"), "expires_at")
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    if issued > current.replace(microsecond=0) and (issued - current).total_seconds() > 300:
        raise ValueError("request_issued_in_future")
    if expires <= current:
        raise ValueError("request_expired")
    if expires <= issued or (expires - issued).total_seconds() > 86400:
        raise ValueError("request_lifetime_invalid")

    supplied_key = request.get("idempotency_key")
    if not isinstance(supplied_key, str) or not SHA256_RE.fullmatch(supplied_key):
        raise ValueError("idempotency_key_invalid")
    unsigned = {key: value for key, value in request.items() if key != "idempotency_key"}
    expected_key = _sha256(_canonical(unsigned))
    if supplied_key != expected_key:
        raise ValueError("idempotency_key_mismatch")
    return request


def validate_ci_context(request: dict, request_path: Path, workspace: Path) -> dict:
    env = os.environ
    actor_id = env.get("GITHUB_ACTOR_ID", "")
    actor = env.get("GITHUB_ACTOR", "")
    repository = env.get("GITHUB_REPOSITORY", "")
    event = env.get("GITHUB_EVENT_NAME", "")
    ref_name = env.get("GITHUB_REF_NAME", "")
    attempt = env.get("GITHUB_RUN_ATTEMPT", "")
    run_id = env.get("GITHUB_RUN_ID", "")
    run_number = env.get("GITHUB_RUN_NUMBER", "")
    run_sha = env.get("GITHUB_SHA", "")
    before_sha = env.get("FORGE_OPEN_EVENT_BEFORE", "")
    app_actor_id = env.get("FORGE_OPEN_APP_ACTOR_ID", "").strip()
    owner_actor = actor_id == EXPECTED_ACTOR_ID and actor == EXPECTED_ACTOR
    app_actor = bool(app_actor_id) and actor_id == app_actor_id and actor.endswith("[bot]")
    if not (owner_actor or app_actor):
        raise ValueError("github_actor_not_authorized")
    auth_method = "owner_authorized_github_push" if owner_actor else "github_app_installation_token"
    if repository != RECEIVER_REPOSITORY or event != "push":
        raise ValueError("github_event_not_authorized")
    if ref_name != "open-receiver/" + request["job_id"]:
        raise ValueError("request_branch_identity_mismatch")
    if attempt != "1":
        raise ValueError("workflow_rerun_rejected")
    if not run_id.isdigit() or not run_number.isdigit():
        raise ValueError("github_run_identity_invalid")
    if not SHA1_RE.fullmatch(run_sha) or not SHA1_RE.fullmatch(before_sha):
        raise ValueError("github_commit_identity_invalid")

    relative = request_path.resolve().relative_to(workspace.resolve()).as_posix()
    expected_path = "requests/forge-job-" + request["job_id"] + ".json"
    if relative != expected_path:
        raise ValueError("request_path_identity_mismatch")
    check = subprocess.run(
        ["git", "cat-file", "-e", f"{before_sha}:{relative}"],
        cwd=str(workspace), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
    )
    if check.returncode == 0:
        raise ValueError("request_replay_rejected")
    if check.returncode not in (1, 128):
        raise ValueError("request_history_check_failed")
    return {
        "actor": actor,
        "actor_id": actor_id,
        "auth_method": auth_method,
        "repository": repository,
        "event": event,
        "branch": ref_name,
        "run_id": run_id,
        "run_number": run_number,
        "run_attempt": attempt,
        "commit_sha": run_sha,
        "before_sha": before_sha,
    }


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError("output_symlink_rejected")
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(_json_bytes(value))
    temporary.replace(path)


def _read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("persisted_json_unreadable") from exc
    if not isinstance(value, dict):
        raise ValueError("persisted_json_invalid")
    return value


def _safe_child(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError("artifact_relative_path_invalid")
    candidate = (root / relative).resolve()
    if candidate != root.resolve() and root.resolve() not in candidate.parents:
        raise ValueError("artifact_path_escape_rejected")
    current = root
    for part in Path(relative).parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("artifact_symlink_rejected")
    return candidate


def _verify_output(job_dir: Path, request: dict) -> dict:
    manifest_path = job_dir / "result-manifest.json"
    manifest = _read_json(manifest_path)
    if manifest.get("job_id") != request["job_id"] or manifest.get("correlation_id") != request["correlation_id"]:
        raise ValueError("result_manifest_identity_mismatch")
    file_entries = manifest.get("files")
    if not isinstance(file_entries, list) or not file_entries:
        raise ValueError("result_manifest_files_invalid")
    verified = {}
    for entry in file_entries:
        if not isinstance(entry, dict) or set(entry) != {"path", "bytes", "sha256"}:
            raise ValueError("result_manifest_entry_invalid")
        target = _safe_child(job_dir, entry["path"])
        data = target.read_bytes()
        digest = _sha256(data)
        if len(data) != entry["bytes"] or digest != entry["sha256"]:
            raise ValueError("result_readback_checksum_mismatch")
        verified[entry["path"]] = data

    ack = json.loads(verified["acknowledgement.json"].decode("utf-8"))
    handoff = json.loads(verified["result-handoff.json"].decode("utf-8"))
    result = json.loads(verified["research-result.json"].decode("utf-8"))
    artifact_manifest = json.loads(verified["research-artifact.manifest.json"].decode("utf-8"))
    if ack.get("status") != "accepted" or handoff.get("status") != "completed" or result.get("status") != "completed":
        raise ValueError("result_status_verification_failed")
    if (
        handoff.get("job_id") != request["job_id"]
        or result.get("task_id") != handoff.get("execution", {}).get("task_id")
    ):
        raise ValueError("result_correlation_verification_failed")
    if artifact_manifest.get("source_sha256") != _sha256(verified["research-result.json"]):
        raise ValueError("artifact_manifest_source_checksum_mismatch")
    if _sha256(verified["research-artifact.manifest.json"]) != handoff.get("artifact", {}).get("manifest_sha256"):
        raise ValueError("artifact_manifest_readback_checksum_mismatch")
    if _sha256(verified["research-artifact.zip"]) != handoff.get("artifact", {}).get("archive_sha256"):
        raise ValueError("artifact_archive_readback_checksum_mismatch")
    try:
        import io
        with zipfile.ZipFile(io.BytesIO(verified["research-artifact.zip"]), "r") as bundle:
            if bundle.testzip() is not None or set(bundle.namelist()) != {"research-result.json", "MANIFEST.json"}:
                raise ValueError("artifact_archive_structure_invalid")
            if bundle.read("research-result.json") != verified["research-result.json"]:
                raise ValueError("artifact_archive_result_mismatch")
            if bundle.read("MANIFEST.json") != verified["research-artifact.manifest.json"]:
                raise ValueError("artifact_archive_manifest_mismatch")
    except zipfile.BadZipFile as exc:
        raise ValueError("artifact_archive_invalid") from exc
    return {
        "status": "readback_verified",
        "job_id": request["job_id"],
        "files_verified": len(verified),
        "result_sha256": _sha256(verified["research-result.json"]),
        "manifest_sha256": _sha256(verified["research-artifact.manifest.json"]),
        "archive_sha256": _sha256(verified["research-artifact.zip"]),
    }


def process_job(
    request_path: Path,
    workspace: Path,
    output_dir: Path,
    *,
    ci_context: bool = False,
    replay_check: bool = False,
) -> dict:
    from zenith_engine.engine import run_task

    root = workspace.resolve()
    request, request_sha = load_request(request_path)
    context = validate_ci_context(request, request_path, root) if ci_context else {
        "actor": "local-test", "actor_id": None, "repository": RECEIVER_REPOSITORY,
        "event": "local-test", "branch": None, "run_id": None, "run_number": None,
        "run_attempt": None, "commit_sha": None, "before_sha": None,
    }

    base = output_dir if output_dir.is_absolute() else root / output_dir
    base = base.resolve()
    if root != base and root not in base.parents:
        raise ValueError("output_directory_outside_workspace")
    job_dir = base / request["job_id"]
    job_dir.mkdir(parents=True, exist_ok=True)
    state_path = job_dir / "execution-state.json"
    state = _read_json(state_path) if state_path.exists() else None

    if state is not None:
        if state.get("idempotency_key") != request["idempotency_key"] or state.get("request_sha256") != request_sha:
            raise ValueError("job_idempotency_conflict")
        if state.get("status") == "completed":
            verified = _verify_output(job_dir, request)
            return {
                "status": "duplicate_replay_reused",
                "execution_reused": True,
                "job_id": request["job_id"],
                "correlation_id": request["correlation_id"],
                "readback": verified,
            }
    elif replay_check:
        raise ValueError("replay_without_completed_record")

    if replay_check:
        raise ValueError("replay_without_completed_record")

    ack_path = job_dir / "acknowledgement.json"
    if not ack_path.exists():
        acknowledgement = {
            "schema_version": "forge.open-ack.v1",
            "job_id": request["job_id"],
            "correlation_id": request["correlation_id"],
            "idempotency_key": request["idempotency_key"],
            "source_repository": SOURCE_REPOSITORY,
            "receiver_repository": RECEIVER_REPOSITORY,
            "status": "accepted",
            "accepted_at": _now(),
            "accepted_by": {
                "mechanism": context["auth_method"],
                "actor": context["actor"],
                "actor_id": context["actor_id"],
            },
            "capability_id": CAPABILITY_ID,
            "contract_version": CONTRACT_VERSION,
            "data_classification": "PUBLIC",
            "cost_ceiling_idr": 0,
        }
        _write_json(ack_path, acknowledgement)
    else:
        acknowledgement = _read_json(ack_path)
        if (
            acknowledgement.get("job_id") != request["job_id"]
            or acknowledgement.get("correlation_id") != request["correlation_id"]
            or acknowledgement.get("idempotency_key") != request["idempotency_key"]
        ):
            raise ValueError("acknowledgement_identity_conflict")

    _write_json(state_path, {
        "job_id": request["job_id"], "idempotency_key": request["idempotency_key"],
        "request_sha256": request_sha, "status": "running", "updated_at": _now(),
    })

    engine_task_id = "labrun-" + request["job_id"]
    engine_task = {
        "schema_version": 1,
        "task_id": engine_task_id,
        "task_type": "research_execute",
        "inputs": request["payload"]["inputs"],
    }
    task_path = root / "artifacts" / "forge-open-tasks" / (request["job_id"] + ".json")
    task_bytes = _json_bytes(engine_task)
    if task_path.exists():
        if task_path.is_symlink() or task_path.read_bytes() != task_bytes:
            raise ValueError("persisted_engine_task_conflict")
    else:
        task_path.parent.mkdir(parents=True, exist_ok=True)
        task_path.write_bytes(task_bytes)

    result_path = root / "artifacts" / "runs" / (engine_task_id + ".json")
    if result_path.exists():
        engine_result = _read_json(result_path)
        if engine_result.get("task_id") != engine_task_id or engine_result.get("task_type") != "research_execute":
            raise ValueError("persisted_engine_result_conflict")
    else:
        run_task(task_path, root)
        engine_result = _read_json(result_path)

    research_payload = engine_result.get("result")
    if engine_result.get("status") != "completed" or not isinstance(research_payload, dict):
        raise ValueError("open_execution_not_completed")
    evidence_count = research_payload.get("evidence_count")
    if not isinstance(evidence_count, int) or evidence_count < 1:
        raise ValueError("open_execution_returned_no_public_evidence")
    if research_payload.get("network_used") is not True or research_payload.get("external_ai_used") is not False:
        raise ValueError("open_execution_policy_mismatch")

    artifact_id = "forge-open-" + request["job_id"].replace("_", "-")
    package_task_id = "package-" + request["job_id"]
    package_task = {
        "schema_version": 1,
        "task_id": package_task_id,
        "task_type": "package_artifact",
        "inputs": {
            "source": str(result_path.relative_to(root)).replace("\\", "/"),
            "artifact_id": artifact_id,
            "version": "0.1.0",
            "license_note": "Source-specific licenses and attribution require independent review before redistribution.",
        },
    }
    package_task_path = root / "artifacts" / "forge-open-tasks" / (request["job_id"] + "-package.json")
    package_task_bytes = _json_bytes(package_task)
    if package_task_path.exists():
        if package_task_path.is_symlink() or package_task_path.read_bytes() != package_task_bytes:
            raise ValueError("persisted_package_task_conflict")
    else:
        package_task_path.write_bytes(package_task_bytes)

    package_result_path = root / "artifacts" / "runs" / (package_task_id + ".json")
    if package_result_path.exists():
        package_record = _read_json(package_result_path)
        if package_record.get("task_id") != package_task_id or package_record.get("task_type") != "package_artifact":
            raise ValueError("persisted_package_result_conflict")
    else:
        run_task(package_task_path, root)
        package_record = _read_json(package_result_path)
    package_result = package_record.get("result")
    if package_record.get("status") != "completed" or not isinstance(package_result, dict):
        raise ValueError("open_artifact_package_not_completed")

    archive_path = _safe_child(root, package_result["archive"])
    package_manifest_path = _safe_child(root, package_result["manifest"])
    result_bytes = result_path.read_bytes()
    archive_bytes = archive_path.read_bytes()
    package_manifest_bytes = package_manifest_path.read_bytes()
    if _sha256(result_bytes) != package_result.get("source_sha256"):
        raise ValueError("open_result_checksum_mismatch")
    if _sha256(archive_bytes) != package_result.get("archive_sha256"):
        raise ValueError("open_archive_checksum_mismatch")
    if _sha256(package_manifest_bytes) != package_result.get("manifest_sha256"):
        raise ValueError("open_manifest_checksum_mismatch")

    handoff = {
        "schema_version": "forge.open-result.v1",
        "job_id": request["job_id"],
        "correlation_id": request["correlation_id"],
        "idempotency_key": request["idempotency_key"],
        "source_repository": SOURCE_REPOSITORY,
        "source_commit_sha": request["source"]["commit_sha"],
        "receiver_repository": RECEIVER_REPOSITORY,
        "receiver_repository_id": RECEIVER_REPOSITORY_ID,
        "receiver_commit_sha": context["commit_sha"],
        "capability_id": CAPABILITY_ID,
        "status": "completed",
        "acknowledged": True,
        "execution": {
            "engine": "zenith_engine.engine.run_task",
            "task_id": engine_task_id,
            "task_type": "research_execute",
            "runtime": "LABRUN GitHub-hosted Actions runner",
            "evidence_count": evidence_count,
            "evidence_sha256": research_payload.get("evidence_sha256"),
            "provider_record_counts": research_payload.get("provider_record_counts", {}),
            "provider_errors": len(research_payload.get("errors", [])),
            "network_used": True,
            "external_ai_used": False,
            "cost": 0,
        },
        "artifact": {
            "artifact_id": package_result["artifact_id"],
            "version": package_result["version"],
            "archive_path": "research-artifact.zip",
            "manifest_path": "research-artifact.manifest.json",
            "source_result_sha256": _sha256(result_bytes),
            "manifest_sha256": _sha256(package_manifest_bytes),
            "archive_sha256": _sha256(archive_bytes),
            "redistribution_status": "review_required",
        },
        "sender_authentication": {
            "method": context["auth_method"],
            "actor": context["actor"],
            "actor_id": context["actor_id"],
            "note": "The FORGE source identity is declared in the envelope; the authenticated transport identity is the allowlisted LABRUN repository-owner GitHub actor, not a private FORGE service credential.",
        },
        "workflow": {
            "repository": context["repository"],
            "event": context["event"],
            "branch": context["branch"],
            "run_id": context["run_id"],
            "run_number": context["run_number"],
            "run_attempt": context["run_attempt"],
            "commit_sha": context["commit_sha"],
        },
        "completed_at": _now(),
    }

    copies = {
        "research-result.json": result_bytes,
        "research-artifact.zip": archive_bytes,
        "research-artifact.manifest.json": package_manifest_bytes,
    }
    for filename, data in copies.items():
        target = job_dir / filename
        if target.exists() and target.read_bytes() != data:
            raise ValueError("result_output_conflict")
        if not target.exists():
            target.write_bytes(data)
    _write_json(job_dir / "result-handoff.json", handoff)

    names = [
        "acknowledgement.json", "research-result.json", "research-artifact.zip",
        "research-artifact.manifest.json", "result-handoff.json",
    ]
    entries = []
    for name in names:
        data = (job_dir / name).read_bytes()
        entries.append({"path": name, "bytes": len(data), "sha256": _sha256(data)})
    manifest = {
        "schema_version": "forge.open-result-manifest.v1",
        "job_id": request["job_id"],
        "correlation_id": request["correlation_id"],
        "receiver_repository": RECEIVER_REPOSITORY,
        "receiver_commit_sha": context["commit_sha"],
        "files": entries,
        "readback_required": True,
        "created_at": _now(),
    }
    _write_json(job_dir / "result-manifest.json", manifest)
    verified = _verify_output(job_dir, request)
    _write_json(state_path, {
        "job_id": request["job_id"], "idempotency_key": request["idempotency_key"],
        "request_sha256": request_sha, "status": "completed",
        "result_manifest_sha256": _sha256((job_dir / "result-manifest.json").read_bytes()),
        "completed_at": _now(),
    })
    return {
        "status": "completed",
        "job_id": request["job_id"],
        "correlation_id": request["correlation_id"],
        "acknowledgement": "accepted",
        "execution": "completed",
        "artifact": package_result,
        "readback": verified,
        "output_directory": str(job_dir.relative_to(root)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one bounded FORGE-to-LABRUN public research job")
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--workspace", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/forge-open-receiver"))
    parser.add_argument("--ci-context", action="store_true")
    parser.add_argument("--replay-check", action="store_true")
    args = parser.parse_args()
    try:
        result = process_job(
            args.request, args.workspace, args.output_dir,
            ci_context=args.ci_context, replay_check=args.replay_check,
        )
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except Exception as exc:
        # Deliberately avoid printing input, provider responses, or environment values.
        code = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        print(json.dumps({"status": "blocked", "reason": code}, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
