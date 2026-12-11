#!/usr/bin/env python3
"""Automated cross-surface consistency check against the canonical registry.

Fetches the public surfaces over HTTPS (no credentials), compares them with
CANONICAL_EVIDENCE_RECONCILIATION.json, and writes CROSS_SURFACE_CONSISTENCY_REPORT.json.
A surface that cannot be fetched is NOT VERIFIED, never healthy.
"""
from __future__ import annotations

import hashlib
import json
import re
import socket
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
SITES = ["https://cainstudio.online", "https://mcpgate.online", "https://clawx.click"]
HF = "https://vicentenoriega-cain-42.static.hf.space"
UA = {"User-Agent": "cain42-consistency-check/1"}
STATUS = "AGI: NOT ESTABLISHED"
OVERCLAIM = [r"independently replicated", r"independent replication (?:confirmed|achieved|complete)",
             r"AGI (?:achieved|established)", r"\bAGI-certified\b", r"unrestricted RSI",
             r"externally (?:validated|replicated)"]
NEGATION = re.compile(r"\b(not|no|0|zero|never|until|pending|blocked|awaiting|without)\b", re.I)


def fetch(url):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:  # noqa: BLE001
        return f"ERROR {type(e).__name__}", b""


def overclaims(text):
    hits = []
    for pat in OVERCLAIM:
        for m in re.finditer(pat, text, re.I):
            ctx = text[max(0, m.start() - 120): m.end() + 60]
            if not NEGATION.search(ctx):
                hits.append(re.sub(r"\s+", " ", ctx)[:220])
    return hits


def main():
    canon = json.loads((PKG / "CANONICAL_EVIDENCE_RECONCILIATION.json").read_text())
    rep = {"schema": "cain42.cross_surface_consistency.v1",
           "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "checks": [],
           "surfaces": {}}

    def check(cid, ok, detail, severity="MEDIUM"):
        rep["checks"].append({"id": cid, "status": "PASS" if ok is True else ("NOT_VERIFIED" if ok is None else "FAIL"),
                              "severity": severity, "detail": detail})

    sq = {}
    for s in SITES:
        code, body = fetch(s + "/rsi-squares.json")
        rep["surfaces"][s + "/rsi-squares.json"] = {"http": code, "sha256": hashlib.sha256(body).hexdigest() if body else None}
        if code == 200:
            try:
                sq[s] = json.loads(body)
            except Exception:
                check(f"json:{s}/rsi-squares.json", False, "invalid JSON", "HIGH")
    hashes = {v["sha256"] for k, v in rep["surfaces"].items() if k.endswith("rsi-squares.json") and v["sha256"]}
    check("squares_identical_across_3_sites", len(hashes) == 1 and len(sq) == 3, f"{len(hashes)} distinct of {len(sq)} fetched")
    if sq:
        squares = next(iter(sq.values()))["squares"]
        claims = {c["claim_id"]: c for c in canon["claims_from_rsi_squares"]}
        for s in squares:
            c = claims.get(s["id"])
            check(f"square_in_canonical:{s['id']}", c is not None, s.get("bundle"))
            if c:
                check(f"square_bundle_matches:{s['id']}", c["experiment_id"] == s.get("bundle"),
                      f"{s.get('bundle')} vs {c['experiment_id']}")
            labelled = s.get("status", "")
            qual = s.get("replication_qualifier") or (s.get("content") or {}).get("not_shown", "")
            ok = labelled not in ("VERIFIED",) or bool(re.search(r"no external|0 independent|not independent", json.dumps(s), re.I))
            check(f"square_status_qualified:{s['id']}", ok,
                  f"status={labelled!r}; canonical={c and c['canonical_verdict']}", "MEDIUM")
            sealed_ok = (s.get("seal_root_matches_bundle") is True or
                         (s.get("seal_root") and s.get("seal_root") == s.get("bundle_root")))
            check(f"square_sealed_and_root_matches:{s['id']}", bool(sealed_ok),
                  f"seal {s.get('seal')} seal_root={str(s.get('seal_root'))[:12]} bundle_root={str(s.get('bundle_root'))[:12]}", "HIGH")
            if s.get("status") != "ARTIFACT_VERIFIED":
                check(f"square_status_flag:{s['id']}", False,
                      f"status {s.get('status')}: {str(s.get('resolution'))[:160]}", "MEDIUM")
    for s in SITES + [HF]:
        url = s + ("/index.html" if s == HF else "/")
        code, body = fetch(url)
        rep["surfaces"][url] = {"http": code, "bytes": len(body)}
        if code != 200:
            check(f"reachable:{url}", None, f"HTTP {code}", "HIGH"); continue
        text = body.decode("utf-8", "replace")
        check(f"status_line_present:{url}", STATUS in text or "AGI: NOT ESTABLISHED" in text.replace("&nbsp;", " "),
              "mandatory status line")
        hits = overclaims(re.sub(r"<[^>]+>", " ", text))
        check(f"no_unqualified_overclaim:{url}", not hits, hits[:5], "HIGH")
    try:
        socket.gethostbyname("audit.cainstudio.online")
        code, _ = fetch("https://audit.cainstudio.online/")
        check("audit.cainstudio.online", code == 200 or None, f"HTTP {code}", "LOW")
    except Exception as e:  # noqa: BLE001
        check("audit.cainstudio.online", None, f"not resolvable ({type(e).__name__}); NOT VERIFIED", "LOW")
    code, body = fetch(SITES[0] + "/rsi-claims.json")
    if code == 200:
        t = body.decode("utf-8", "replace")
        check("claims_registry_mentions_a33ac0a_missing", ("a33ac0a" not in t) or bool(re.search(r"a33ac0a.{0,200}(MISSING|WITHDRAWN)", t)),
              "commit a33ac0a must not be cited as present", "HIGH")
        check("claims_registry_no_unqualified_overclaim", not overclaims(t), overclaims(t)[:5], "HIGH")
    s = {"PASS": 0, "FAIL": 0, "NOT_VERIFIED": 0}
    for c in rep["checks"]:
        s[c["status"]] += 1
    rep["summary"] = s
    rep["independent_replication_count_canonical"] = canon["independent_replication_count"]
    out = HERE / "CHECK_SURFACES_REPORT.json"
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(s))
    for c in rep["checks"]:
        if c["status"] != "PASS":
            print(c["status"], c["id"], str(c["detail"])[:200])


if __name__ == "__main__":
    main()
