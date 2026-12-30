"""LABRUN cross-disciplinary research evidence toolkit.

Offline and deterministic. Source discovery is supplied as cited records; this
package validates evidence relationships and produces reproducible review artifacts.
"""
from .engine import ResearchValidationError, build_package, validate_record

__all__ = ["ResearchValidationError", "build_package", "validate_record"]
