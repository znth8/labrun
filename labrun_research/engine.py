"""Validate research evidence records and build reproducible review packages."""
from __future__ import annotations

from datetime import date, datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlparse

METHODS = {
    "evidence_map", "narrative_review", "scoping_review",
    "systematic_review", "technology_scan", "comparative_analysis",
}
SOURCE_TYPES = {"paper", "article", "book", "standard", "dataset", "documentation", "report", "web"}
CONFIDENCE = {"low", "medium", "high"}
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$")
MAX_RECORD_BYTES = 10 * 1024 * 1024
MAX_DOMAINS = 100
MAX_SOURCES = 1000
MAX_FINDINGS = 5000
MAX_TEXT_ITEMS = 1000
MAX_FIELD_CHARS = 20_000
MAX_URL_CHARS = 2_048


class ResearchValidationError(ValueError):
    """A research record is incomplete, inconsistent, or not traceable."""


def _nonempty(value: Any, field: str, *, max_length: int = MAX_FIELD_CHARS) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ResearchValidationError(field + "_required")
    result = value.strip()
    if len(result) > max_length:
        raise ResearchValidationError(field + "_too_long")
    return result


def _optional_text(value: Any, field: str, default: str = "", *, max_length: int = MAX_FIELD_CHARS) -> str:
    if value is None:
        value = default
    if not isinstance(value, str):
        raise ResearchValidationError(field + "_must_be_string")
    result = value.strip()
    if len(result) > max_length:
        raise ResearchValidationError(field + "_too_long")
    return result


def validate_record(record: dict[str, Any]) -> dict[str, Any]:
    """Validate an evidence-review record; return a normalized JSON-safe copy."""
    if not isinstance(record, dict):
        raise ResearchValidationError("record_must_be_object")
    try:
        encoded_size = len(json.dumps(record, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8"))
    except (TypeError, ValueError) as exc:
        raise ResearchValidationError("record_must_be_json_compatible") from exc
    if encoded_size > MAX_RECORD_BYTES:
        raise ResearchValidationError("record_size_limit")
    if record.get("schema_version") != "1.0":
        raise ResearchValidationError("unsupported_schema_version")
    research_id = _nonempty(record.get("research_id"), "research_id")
    if not SAFE_ID.fullmatch(research_id):
        raise ResearchValidationError("research_id_invalid")
    title = _nonempty(record.get("title"), "title")
    question = _nonempty(record.get("research_question"), "research_question")
    method = _nonempty(record.get("method"), "method")
    if method not in METHODS:
        raise ResearchValidationError("method_unsupported")

    domains = record.get("domains")
    if not isinstance(domains, list) or not domains or len(domains) > MAX_DOMAINS or any(
        not isinstance(item, str) or not item.strip() or len(item) > MAX_FIELD_CHARS for item in domains
    ):
        raise ResearchValidationError("domains_must_be_nonempty_string_list")

    sources = record.get("sources")
    if not isinstance(sources, list) or len(sources) > MAX_SOURCES:
        raise ResearchValidationError("sources_must_be_list_within_limit")
    source_ids: set[str] = set()
    normalized_sources = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            raise ResearchValidationError(f"source_{index}_must_be_object")
        source_id = _nonempty(source.get("id"), f"source_{index}_id")
        if not SAFE_ID.fullmatch(source_id) or source_id in source_ids:
            raise ResearchValidationError("source_id_invalid_or_duplicate")
        source_ids.add(source_id)
        source_title = _nonempty(source.get("title"), f"source_{source_id}_title")
        url = _nonempty(source.get("url"), f"source_{source_id}_url", max_length=MAX_URL_CHARS)
        try:
            parsed = urlparse(url)
            hostname = parsed.hostname
            parsed.port  # Force validation of malformed or out-of-range ports.
        except ValueError as exc:
            raise ResearchValidationError(f"source_{source_id}_url_invalid") from exc
        if (
            parsed.scheme != "https"
            or not hostname
            or parsed.username is not None
            or parsed.password is not None
            or any(character.isspace() or ord(character) < 33 for character in url)
        ):
            raise ResearchValidationError(f"source_{source_id}_url_must_be_public_https")
        source_type = _nonempty(source.get("type"), f"source_{source_id}_type")
        if source_type not in SOURCE_TYPES:
            raise ResearchValidationError(f"source_{source_id}_type_unsupported")
        accessed = _nonempty(source.get("accessed_at"), f"source_{source_id}_accessed_at")
        try:
            date.fromisoformat(accessed)
        except ValueError as exc:
            raise ResearchValidationError(f"source_{source_id}_accessed_at_invalid") from exc
        year = source.get("publication_year")
        if year is not None and (isinstance(year, bool) or not isinstance(year, int) or not 1000 <= year <= 2100):
            raise ResearchValidationError(f"source_{source_id}_publication_year_invalid")
        normalized_sources.append({
            "id": source_id,
            "title": source_title,
            "url": url,
            "type": source_type,
            "publisher": _optional_text(source.get("publisher"), f"source_{source_id}_publisher", "unspecified") or "unspecified",
            "publication_year": year,
            "accessed_at": accessed,
            "license": _optional_text(source.get("license"), f"source_{source_id}_license", "unspecified") or "unspecified",
            "summary": _optional_text(source.get("summary"), f"source_{source_id}_summary"),
        })

    findings = record.get("findings", [])
    if not isinstance(findings, list) or len(findings) > MAX_FINDINGS:
        raise ResearchValidationError("findings_must_be_list_within_limit")
    finding_ids: set[str] = set()
    normalized_findings = []
    for index, finding in enumerate(findings):
        if not isinstance(finding, dict):
            raise ResearchValidationError(f"finding_{index}_must_be_object")
        finding_id = _nonempty(finding.get("id"), f"finding_{index}_id")
        if not SAFE_ID.fullmatch(finding_id) or finding_id in finding_ids:
            raise ResearchValidationError("finding_id_invalid_or_duplicate")
        finding_ids.add(finding_id)
        statement = _nonempty(finding.get("statement"), f"finding_{finding_id}_statement")
        refs = finding.get("source_ids")
        if not isinstance(refs, list) or not refs or any(ref not in source_ids for ref in refs):
            raise ResearchValidationError(f"finding_{finding_id}_has_unresolved_sources")
        confidence = _nonempty(finding.get("confidence"), f"finding_{finding_id}_confidence")
        if confidence not in CONFIDENCE:
            raise ResearchValidationError(f"finding_{finding_id}_confidence_invalid")
        normalized_findings.append({
            "id": finding_id,
            "statement": statement,
            "source_ids": sorted(set(refs)),
            "confidence": confidence,
            "limitations": _optional_text(finding.get("limitations"), f"finding_{finding_id}_limitations"),
        })

    gaps = record.get("research_gaps", [])
    limitations = record.get("limitations", [])
    method_notes = record.get("method_notes", [])
    for field, value in (("research_gaps", gaps), ("limitations", limitations), ("method_notes", method_notes)):
        if not isinstance(value, list) or len(value) > MAX_TEXT_ITEMS or any(
            not isinstance(v, str) or not v.strip() or len(v) > MAX_FIELD_CHARS for v in value
        ):
            raise ResearchValidationError(field + "_must_be_bounded_string_list")

    return {
        "schema_version": "1.0",
        "research_id": research_id,
        "title": title,
        "research_question": question,
        "domains": sorted(set(v.strip() for v in domains)),
        "method": method,
        "method_notes": [v.strip() for v in method_notes],
        "sources": sorted(normalized_sources, key=lambda item: item["id"]),
        "findings": sorted(normalized_findings, key=lambda item: item["id"]),
        "research_gaps": [v.strip() for v in gaps],
        "limitations": [v.strip() for v in limitations],
        "status": str(record.get("status", "draft")).strip() or "draft",
    }


def render_report(record: dict[str, Any]) -> str:
    """Render a compact evidence review with explicit source traceability."""
    data = validate_record(record)
    lines = [
        f"# {data['title']}", "",
        f"**Research ID:** `{data['research_id']}`  ",
        f"**Status:** {data['status']}  ",
        f"**Method:** {data['method']}  ",
        f"**Domains:** {', '.join(data['domains'])}", "",
        "## Research question", "", data["research_question"], "",
        "## Method notes", "",
    ]
    lines.extend([f"- {value}" for value in data["method_notes"]] or ["- Not supplied."])
    lines.extend(["", "## Evidence-backed findings", ""])
    if data["findings"]:
        for finding in data["findings"]:
            refs = ", ".join(f"[{source_id}]" for source_id in finding["source_ids"])
            lines.extend([
                f"### {finding['id']}", "",
                finding["statement"], "",
                f"- Sources: {refs}",
                f"- Confidence assessment: {finding['confidence']}",
            ])
            if finding["limitations"]:
                lines.append(f"- Finding limitation: {finding['limitations']}")
            lines.append("")
    else:
        lines.extend(["No findings have been entered yet.", ""])
    lines.extend(["## Sources", ""])
    if data["sources"]:
        for source in data["sources"]:
            year = source["publication_year"] or "n.d."
            lines.append(
                f"- **[{source['id']}]** {source['title']} ({year}). "
                f"{source['publisher']}. {source['url']}. "
                f"Type: {source['type']}; accessed: {source['accessed_at']}; "
                f"license: {source['license']}."
            )
            if source["summary"]:
                lines.append(f"  - Note: {source['summary']}")
    else:
        lines.append("No sources recorded.")
    lines.extend(["", "## Research gaps", ""])
    lines.extend([f"- {value}" for value in data["research_gaps"]] or ["- Not yet assessed."])
    lines.extend(["", "## Limitations", ""])
    lines.extend([f"- {value}" for value in data["limitations"]] or ["- Not yet documented."])
    lines.extend([
        "", "## Interpretation note", "",
        "This report records supplied sources and researcher assessments. "
        "It does not establish peer review, scientific consensus, causality, or truth by itself.",
        "",
    ])
    return "\n".join(lines)


def build_package(record: dict[str, Any], output_dir: str | Path) -> dict[str, Any]:
    """Create a new immutable-style package directory; never overwrite output."""
    data = validate_record(record)
    destination = Path(output_dir)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("output_directory_must_not_exist")
    destination.mkdir(parents=True, exist_ok=False)
    normalized = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    report = render_report(data) + "\n"
    files = {
        "research-record.json": normalized.encode("utf-8"),
        "research-report.md": report.encode("utf-8"),
    }
    records = []
    for filename, payload in files.items():
        (destination / filename).write_bytes(payload)
        records.append({
            "path": filename,
            "bytes": len(payload),
            "sha256": sha256(payload).hexdigest(),
        })
    manifest = {
        "schema_version": "1.0",
        "research_id": data["research_id"],
        "artifact_type": "cross-disciplinary-evidence-review",
        "method": data["method"],
        "files": sorted(records, key=lambda item: item["path"]),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "verification": "sha256",
    }
    manifest_path = destination / "ARTIFACT_MANIFEST.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return {"output_dir": str(destination), "file_count": len(files), "manifest": str(manifest_path)}
