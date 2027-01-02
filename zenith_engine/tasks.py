"""LABRUN's bounded public-source research and experiment adapters.

Network access is restricted to fixed public metadata APIs. No arbitrary URLs,
shell commands, credentials, private repositories, or remote task dispatch.
"""
from __future__ import annotations

import hashlib
import json
import re
import socket
import time
from urllib.error import HTTPError, URLError
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

MAX_QUERY_CHARS = 240
MAX_QUERIES = 3
MAX_RESULTS_PER_PROVIDER_QUERY = 3
MAX_RESPONSE_BYTES = 1_000_000
TIMEOUT_SECONDS = 10
PROVIDER_MAX_ATTEMPTS = 3
PROVIDER_RETRY_BASE_SECONDS = 0.25
TRANSIENT_HTTP_STATUS_CODES = {429, 500, 502, 503, 504}
USER_AGENT = "LABRUN-Public-Research/0.2 (bounded metadata discovery)"
CROSSREF = "https://api.crossref.org/works"
WIKIPEDIA = "https://en.wikipedia.org/w/api.php"
ALLOWED_HOSTS = {"api.crossref.org", "en.wikipedia.org"}


def _validate_topic(inputs):
    topic = inputs.get("topic")
    if not isinstance(topic, str) or not topic.strip() or len(topic) > MAX_QUERY_CHARS:
        raise ValueError("topic must be 1-240 characters")
    scope = inputs.get("scope", "public")
    if scope not in ("public", "synthetic"):
        raise ValueError("only public or synthetic scope is accepted")
    return topic.strip(), scope


def _queries(topic, questions):
    values = [topic]
    values.extend(q.strip() for q in questions if q.strip())
    result, seen = [], set()
    for value in values:
        normalized = re.sub(r"\s+", " ", value).strip()
        key = normalized.casefold()
        if key and key not in seen:
            seen.add(key)
            result.append(normalized[:MAX_QUERY_CHARS])
        if len(result) >= MAX_QUERIES:
            break
    return result


class _SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, allowed_host):
        super().__init__()
        self.allowed_host = allowed_host

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname != self.allowed_host:
            raise ValueError("provider redirect left the fixed HTTPS host allowlist")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _get_json(url, host):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != host or host not in ALLOWED_HOSTS:
        raise ValueError("provider URL is outside the fixed HTTPS allowlist")
    opener = urllib.request.build_opener(_SameHostRedirect(host))
    for attempt in range(PROVIDER_MAX_ATTEMPTS):
        request = urllib.request.Request(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        try:
            with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                data = response.read(MAX_RESPONSE_BYTES + 1)
            if len(data) > MAX_RESPONSE_BYTES:
                raise ValueError("provider response exceeds size limit")
            return json.loads(data.decode("utf-8"))
        except HTTPError as exc:
            if exc.code not in TRANSIENT_HTTP_STATUS_CODES or attempt + 1 >= PROVIDER_MAX_ATTEMPTS:
                raise
        except (URLError, TimeoutError, socket.timeout):
            if attempt + 1 >= PROVIDER_MAX_ATTEMPTS:
                raise
        time.sleep(PROVIDER_RETRY_BASE_SECONDS * (2 ** attempt))
    raise RuntimeError("provider request exhausted bounded retries")



def _crossref(query):
    params = urllib.parse.urlencode({"query.bibliographic": query, "rows": MAX_RESULTS_PER_PROVIDER_QUERY, "select": "DOI,title,author,published,URL,license,type"})
    payload = _get_json(CROSSREF + "?" + params, "api.crossref.org")
    items = payload.get("message", {}).get("items", [])
    records = []
    for item in items[:MAX_RESULTS_PER_PROVIDER_QUERY]:
        titles = item.get("title") or []
        title = titles[0] if titles else ""
        url = item.get("URL")
        doi = item.get("DOI")
        if not title or not isinstance(url, str) or not url.startswith("https://doi.org/"):
            continue
        authors = []
        for author in item.get("author", [])[:5]:
            name = " ".join(part for part in (author.get("given"), author.get("family")) if part)
            if name:
                authors.append(name)
        date_parts = item.get("published", {}).get("date-parts", [[]])[0]
        year = date_parts[0] if date_parts else None
        license_urls = [x.get("URL") for x in item.get("license", []) if isinstance(x.get("URL"), str)]
        records.append({
            "provider": "Crossref", "title": title[:500], "url": url,
            "doi": doi, "authors": authors, "year": year,
            "license_urls": license_urls[:3], "record_type": item.get("type")
        })
    return records


def _wikipedia(query):
    params = urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrsearch": query,
        "gsrnamespace": 0, "gsrlimit": MAX_RESULTS_PER_PROVIDER_QUERY,
        "prop": "extracts|info", "exintro": 1, "explaintext": 1,
        "inprop": "url", "format": "json", "formatversion": 2
    })
    payload = _get_json(WIKIPEDIA + "?" + params, "en.wikipedia.org")
    pages = payload.get("query", {}).get("pages", [])
    records = []
    for page in pages[:MAX_RESULTS_PER_PROVIDER_QUERY]:
        title, url = page.get("title"), page.get("fullurl")
        if not title or not isinstance(url, str) or not url.startswith("https://en.wikipedia.org/wiki/"):
            continue
        extract = re.sub(r"\s+", " ", page.get("extract", "")).strip()
        records.append({
            "provider": "Wikipedia", "title": title[:500], "url": url,
            "summary": extract[:1200], "license": "CC BY-SA; verify page attribution and current terms"
        })
    return records


def research_plan(inputs, root):
    topic, scope = _validate_topic(inputs)
    questions = inputs.get("questions", [])
    if not isinstance(questions, list) or len(questions) > 12 or any(not isinstance(q, str) or len(q) > MAX_QUERY_CHARS for q in questions):
        raise ValueError("questions must be at most 12 strings of 240 characters")
    return {
        "topic": topic, "scope": scope, "questions": questions,
        "queries": _queries(topic, questions),
        "providers": ["Crossref", "Wikipedia"],
        "method": ["discover public metadata", "deduplicate source records", "review provenance and license", "identify evidence gaps", "propose a reproducible experiment"],
        "network_used": False, "external_ai_used": False, "cost": 0
    }


def research_execute(inputs, root):
    topic, scope = _validate_topic(inputs)
    if scope != "public":
        raise ValueError("source research requires public scope; synthetic scope is for offline experiments")
    questions = inputs.get("questions", [])
    if not isinstance(questions, list) or len(questions) > 12 or any(not isinstance(q, str) or len(q) > MAX_QUERY_CHARS for q in questions):
        raise ValueError("questions must be at most 12 strings of 240 characters")
    queries = _queries(topic, questions)
    evidence, errors, seen = [], [], set()
    provider_counts = {"Crossref": 0, "Wikipedia": 0}
    for query in queries:
        for provider, fn in (("Crossref", _crossref), ("Wikipedia", _wikipedia)):
            try:
                records = fn(query)
                for record in records:
                    key = record["url"].casefold()
                    if key in seen:
                        continue
                    seen.add(key)
                    record["matched_query"] = query
                    evidence.append(record)
                    provider_counts[provider] += 1
            except Exception as exc:
                errors.append({"provider": provider, "query": query, "error": type(exc).__name__})
            time.sleep(0.2)
    evidence.sort(key=lambda row: (row["provider"], row["title"].casefold(), row["url"]))
    canonical = json.dumps(evidence, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return {
        "topic": topic, "scope": scope, "generated_at": datetime.now(timezone.utc).isoformat(),
        "queries": queries, "providers": ["Crossref", "Wikipedia"],
        "provider_record_counts": provider_counts, "evidence_count": len(evidence),
        "evidence": evidence, "errors": errors,
        "limitations": [
            "Metadata discovery is not peer review or proof of correctness.",
            "Search ranking and provider coverage may omit relevant sources.",
            "License and reuse conditions must be checked at the source before redistribution.",
            "Summaries are provider metadata, not independently verified claims."
        ],
        "evidence_sha256": hashlib.sha256(canonical).hexdigest(),
        "network_used": True, "external_ai_used": False, "cost": 0
    }


def experiment(inputs, root):
    """Run deterministic built-in experiments; never executes supplied code."""
    kind = inputs.get("kind", "text_profile")
    if kind != "text_profile":
        raise ValueError("only the built-in text_profile experiment is enabled")
    text = inputs.get("text")
    if not isinstance(text, str) or len(text) > 100_000:
        raise ValueError("text must be a string up to 100000 characters")
    words = re.findall(r"\b[\w'-]+\b", text.casefold())
    frequencies = {}
    for word in words:
        frequencies[word] = frequencies.get(word, 0) + 1
    top = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))[:20]
    encoded = text.encode("utf-8")
    return {
        "experiment": kind, "input_bytes": len(encoded), "characters": len(text),
        "word_count": len(words), "unique_words": len(frequencies),
        "top_terms": [{"term": term, "count": count} for term, count in top],
        "input_sha256": hashlib.sha256(encoded).hexdigest(),
        "deterministic": True, "network_used": False, "external_ai_used": False
    }



def package_artifact(inputs, root):
    """Package one completed LABRUN research JSON for independent archive review."""
    source_value = inputs.get("source")
    artifact_id = inputs.get("artifact_id")
    version = inputs.get("version")
    license_note = inputs.get("license_note")
    if not isinstance(source_value, str) or not source_value.startswith("artifacts/runs/") or not source_value.endswith(".json"):
        raise ValueError("source must reference one JSON file under artifacts/runs/")
    if not isinstance(artifact_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,79}", artifact_id):
        raise ValueError("artifact_id must be a stable lowercase identifier")
    if not isinstance(version, str) or not re.fullmatch(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$", version):
        raise ValueError("version must use semantic version format X.Y.Z")
    if not isinstance(license_note, str) or not license_note.strip() or len(license_note) > 300:
        raise ValueError("license_note must be a short non-empty review note")
    root = root.resolve()
    source = root / source_value
    for part in (source, *source.parents):
        if part == root.parent:
            break
        if part.is_symlink():
            raise ValueError("symlink paths are not accepted in artifact packages")
        if part == root:
            break
    resolved_source = source.resolve()
    if not resolved_source.is_file() or root not in resolved_source.parents:
        raise ValueError("source must be a regular file inside the workspace")
    if source.stat().st_size > 2_000_000:
        raise ValueError("source exceeds 2 MB package limit")
    record = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(record, dict) or record.get("status") != "completed":
        raise ValueError("only completed task outputs may be packaged")
    payload = record.get("result", {})
    if not isinstance(payload, dict):
        raise ValueError("source task result is malformed")
    evidence = payload.get("evidence", [])
    if not isinstance(evidence, list) or len(evidence) > 100:
        raise ValueError("evidence list is invalid or exceeds package limit")
    provenance = []
    license_records = []
    for item in evidence:
        if not isinstance(item, dict):
            continue
        url = item.get("url")
        if isinstance(url, str) and url.startswith("https://") and url not in provenance:
            provenance.append(url)
        if isinstance(url, str):
            license_urls = item.get("license_urls", [])
            if not isinstance(license_urls, list):
                license_urls = []
            license_records.append({
                "provider": item.get("provider"),
                "source_url": url,
                "license": item.get("license"),
                "license_urls": [value for value in license_urls if isinstance(value, str) and value.startswith("https://")][:5]
            })
    source_bytes = source.read_bytes()
    source_digest = hashlib.sha256(source_bytes).hexdigest()
    manifest = {
        "schema_version": 1,
        "artifact_id": artifact_id,
        "version": version,
        "artifact_type": "labrun-public-research",
        "source_task_id": record.get("task_id"),
        "source_task_type": record.get("task_type"),
        "source_path": source_value,
        "source_sha256": source_digest,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "provenance_urls": provenance[:100],
        "source_license_records": license_records[:100],
        "evidence_count": len(evidence),
        "provider_record_counts": payload.get("provider_record_counts", {}),
        "evidence_sha256": payload.get("evidence_sha256"),
        "license_review_note": license_note.strip(),
        "redistribution_status": "review_required",
        "test_status": "validated_by_local_engine_ci",
        "limitations": [
            "Research metadata is not peer review or independent fact verification.",
            "Source-specific licenses and attribution must be checked before redistribution.",
            "The receiving archive must independently verify package contents and digests."
        ]
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    manifest_digest = hashlib.sha256(manifest_bytes).hexdigest()
    manifest["manifest_sha256"] = manifest_digest
    final_manifest = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    package_dir = root / "artifacts" / "packages"
    package_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{artifact_id}-{version}"
    archive = package_dir / f"{stem}.zip"
    manifest_path = package_dir / f"{stem}.manifest.json"
    if archive.exists() or manifest_path.exists():
        raise FileExistsError("artifact package already exists; use a new version")
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr("research-result.json", source_bytes)
        bundle.writestr("MANIFEST.json", final_manifest)
    manifest_path.write_bytes(final_manifest)
    archive_digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    return {
        "artifact_id": artifact_id, "version": version,
        "archive": str(archive.relative_to(root)),
        "manifest": str(manifest_path.relative_to(root)),
        "source_sha256": source_digest, "manifest_sha256": hashlib.sha256(final_manifest).hexdigest(),
        "archive_sha256": archive_digest, "provenance_count": len(provenance),
        "status": "candidate_for_kit_intake", "kit_transfer": "not_performed"
    }

def self_check(inputs, root):
    return {
        "repository": root.name, "workspace_exists": root.is_dir(),
        "task_mode": "bounded-local", "network_used": False,
        "credentials_used": False, "enabled_task_types": sorted(HANDLERS)
    }


HANDLERS = {
    "research_plan": research_plan,
    "research_execute": research_execute,
    "experiment": experiment,
    "package_artifact": package_artifact,
    "self_check": self_check
}
