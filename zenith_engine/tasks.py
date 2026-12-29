"""LABRUN local research planning handlers. This adapter does not fetch the web."""
import re

def research_plan(inputs, root):
    topic = inputs.get("topic")
    if not isinstance(topic, str) or not topic.strip() or len(topic) > 300:
        raise ValueError("topic must be 1-300 characters")
    scope = inputs.get("scope", "public")
    if scope not in ("public", "synthetic"):
        raise ValueError("only public or synthetic research scope is accepted")
    questions = inputs.get("questions", [])
    if not isinstance(questions, list) or len(questions) > 12 or any(not isinstance(q, str) or len(q) > 300 for q in questions):
        raise ValueError("questions must be a list of at most 12 short strings")
    return {"topic": topic.strip(), "scope": scope, "questions": questions, "method": ["define research question", "identify public sources", "record evidence and provenance", "check limitations and license", "propose reproducible experiment"], "network_used": False, "external_ai_used": False, "cost": 0}

def self_check(inputs, root):
    return {"repository": root.name, "workspace_exists": root.is_dir(), "task_mode": "local-only", "network_used": False, "credentials_used": False}

HANDLERS = {"research_plan": research_plan, "self_check": self_check}
