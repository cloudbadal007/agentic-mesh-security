"""Part of the OntoArc enterprise ontology toolkit."""

from pathlib import Path

from agentic_mesh_security.audit.audit_logger import AuditLogger
from agentic_mesh_security.router.delegation import RoutingDecision


def test_audit_logger_report_contains_expected_fields():
    log = "test_audit_logger.jsonl"
    Path(log).unlink(missing_ok=True)
    logger = AuditLogger(log)
    logger.log_decision(
        RoutingDecision("d-1", "analytics_agent", "payment_agent", "ReleaseComplianceHold", False, ["blocked"], 5.0, "2026-01-01T00:00:00+00:00")
    )
    logger.log_attack("d-1", "prompt_injection", {"timestamp": "2026-01-01T00:00:00+00:00"})
    report = AuditLogger.generate_report(log)
    assert report["total_delegations"] == 1
    assert report["blocked"] == 1
    assert report["attacks_by_type"]["prompt_injection"] == 1
