"""LABRUN's bounded public-source research and experiment adapters.

Network access is restricted to fixed public metadata APIs. No arbitrary URLs,
shell commands, credentials, private repositories, or remote task dispatch.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

MAX_QUERY_CHARS = 240
MAX_QUERIES = 3
MAX_RESULTS_PER_PROVIDER_QUERY = 3
MAX_RESPONSE_BYTES = 1_000_000
TIMEOUT_SECONDS = 10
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


def _get_json(url, host):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != host or host not in ALLOWED_HOSTS:
        raise ValueError("provider URL is outside the fixed HTTPS allowlist")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        data = response.read(MAX_RESPONSE_BYTES + 1)
    if len(data) > MAX_RESPONSE_BYTES:
        raise ValueError("provider response exceeds size limit")
    return json.loads(data.decode("utf-8"))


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
    "self_check": self_check
}
