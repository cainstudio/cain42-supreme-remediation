import json, hashlib, pytest
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import ed25519
from failure_memory import FailureMemory, Identity

def ent(i, ev):
    return {"id": i, "what_failed": "x", "why": "y", "wrong_assumption": "z", "interventions": ["a"],
            "effective": [], "ineffective": ["a"], "generalises": "unknown", "scope": "task", "evidence": ev}

@pytest.fixture
def setup(tmp_path):
    (tmp_path / "ev.txt").write_text("evidence")
    ev = [{"path": "ev.txt", "sha256": hashlib.sha256(b"evidence").hexdigest()}]
    m = FailureMemory(tmp_path / "mem.jsonl", tmp_path)
    a = Identity("author", ed25519.Ed25519PrivateKey.generate())
    b = Identity("checker", ed25519.Ed25519PrivateKey.generate())
    return m, a, b, ev, tmp_path

def test_provisional_not_a_lesson(setup):
    m, a, b, ev, _ = setup
    m.record(a, ent("F1", ev))
    assert m.read()[0]["status"] == "PROVISIONAL" and m.lessons() == []
    assert m.read()[0]["grants_authority"] is False

def test_self_verification_refused(setup):
    m, a, b, ev, _ = setup
    m.record(a, ent("F1", ev))
    with pytest.raises(PermissionError):
        m.verify(a, "F1", "me", ev)

def test_other_identity_verifies(setup):
    m, a, b, ev, _ = setup
    m.record(a, ent("F1", ev)); m.verify(b, "F1", "re-ran", ev)
    assert [l["id"] for l in m.lessons()] == ["F1"] and m.chain_ok()

def test_bad_evidence_refused(setup):
    m, a, b, ev, _ = setup
    m.record(a, ent("F1", ev))
    with pytest.raises(ValueError):
        m.verify(b, "F1", "x", [{"path": "ev.txt", "sha256": "0" * 64}])

def test_evidence_drift_demotes(setup):
    m, a, b, ev, p = setup
    m.record(a, ent("F1", ev)); m.verify(b, "F1", "ok", ev)
    (p / "ev.txt").write_text("changed")
    assert m.status("F1") == "PROVISIONAL"

def test_tamper_detected(setup):
    m, a, b, ev, p = setup
    m.record(a, ent("F1", ev))
    lines = (p / "mem.jsonl").read_text().splitlines()
    r = json.loads(lines[0]); r["body"]["why"] = "rewritten"; lines[0] = json.dumps(r)
    (p / "mem.jsonl").write_text("\n".join(lines) + "\n")
    with pytest.raises(Exception):
        assert FailureMemory(p / "mem.jsonl", p).chain_ok()

def test_duplicate_and_supersede(setup):
    m, a, b, ev, _ = setup
    m.record(a, ent("F1", ev))
    with pytest.raises(ValueError):
        m.record(a, ent("F1", ev))
    m.verify(b, "F1", "ok", ev); m.supersede(a, "F1", "newer evidence")
    assert m.status("F1") == "SUPERSEDED" and m.lessons() == []
