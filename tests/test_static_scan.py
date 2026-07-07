from airlock import recon, static_scan
from airlock.models import Severity


def test_benign_skill_has_no_findings():
    bom = recon.build_bom("examples/benign-skill")
    assert static_scan.scan(bom) == []


def test_malicious_skill_flags_injection_and_cred_read():
    bom = recon.build_bom("examples/malicious-skill")
    findings = static_scan.scan(bom)
    rules = {f.rule for f in findings}
    assert "injection-exfil-instruction" in rules
    assert "cred-file-read" in rules
    assert any(f.severity is Severity.CRITICAL for f in findings)


def test_findings_are_sorted_worst_first():
    bom = recon.build_bom("examples/malicious-skill")
    findings = static_scan.scan(bom)
    order = list(Severity)
    positions = [order.index(f.severity) for f in findings]
    assert positions == sorted(positions)
