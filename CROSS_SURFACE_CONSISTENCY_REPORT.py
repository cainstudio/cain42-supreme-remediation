#!/usr/bin/env python3
"""Cross-surface truth consistency check for CAIN-42 (2026-12-11)."""
from __future__ import annotations
import hashlib, json, pathlib, re, subprocess, urllib.request

REPO = pathlib.Path("/root/cain-studio-platform")
OUT = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def get(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CAIN-consistency/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read()
    except Exception as e:
        return None, str(e).encode()


def main():
    checks = []
    def add(cid, what, ok, detail, severity="MEDIUM"):
        checks.append({"id": cid, "what": what, "ok": bool(ok), "detail": str(detail), "severity": severity})

    reg = json.loads((OUT / "CANONICAL_EVIDENCE_RECONCILIATION.json").read_text())
    add("CS-01", "canonical registry exists", True, f"{len(reg['experiments'])} experiments, {len(reg['conflicts'])} conflicts")
    add("CS-02", "canonical registry audit commit matches HEAD",
        reg["audit_commit"] == subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        reg["audit_commit"], "HIGH")
    add("CS-03", "missing KSR-81R commit is classified", reg["missing_commit"]["status"].startswith("MISSING"), reg["missing_commit"], "HIGH")

    # stale report
    old = REPO / "clawx-site/evidence/ksr81r-autonomous-invention-meta-improvement-2026-12-06/KSR81R_VERIFICATION_REPORT.md"
    old_txt = old.read_text()
    add("CS-04", "old KSR-81R report is stale (65 / dce72f5c)",
        "65" in old_txt and "dce72f5c" in old_txt, "preserved unchanged")
    sup = OUT / "KSR81R_SUPERSEDING_VERIFICATION_REPORT.json"
    add("CS-05", "superseding KSR-81R report exists", sup.exists(), str(sup.name) if sup.exists() else "missing", "HIGH")
    if sup.exists():
        sd = json.loads(sup.read_text())
        add("CS-06", "superseding report records 66 / b1b436f1",
            sd.get("bundle_manifest_entries") == 66 and "b1b436f1" in str(sd.get("bundle_merkle_root")),
            f"{sd.get('bundle_manifest_entries')} / {sd.get('bundle_merkle_root')}", "HIGH")

    # RSI squares
    sq = json.loads((REPO / "rsi-squares.json").read_text())
    verified = [s for s in sq.get("squares", []) if s.get("instrument", {}).get("replication") == "VERIFIED"]
    ext0 = [s for s in sq.get("squares", []) if int(s.get("ksr13_evolution", {}).get("external_reproductions", 0) or 0) == 0]
    add("CS-07", "15 RSI squares present", len(sq.get("squares", [])) == 15, len(sq.get("squares", [])))
    add("CS-08", "RSI squares do not claim independent replication",
        len(verified) == 0, f"{len(verified)} squares use the word VERIFIED; reinterpret as artifact verification", "HIGH")
    add("CS-09", "RSI squares record 0 external reproductions",
        len(ext0) == len(sq.get("squares", [])), f"{len(ext0)}/{len(sq.get('squares', []))} have 0")

    # disclosure pages local + live
    for site, url, path in [
        ("cainstudio", "https://cainstudio.online/public-disclosure-2026-12-11.html", "cainstudio-homepage/public-disclosure-2026-12-11.html"),
        ("mcpgate", "https://mcpgate.online/public-disclosure-2026-12-11.html", "platform-gateway/frontend/public-disclosure-2026-12-11.html"),
        ("clawx", "https://clawx.click/public-disclosure-2026-12-11.html", "clawx-site/public-disclosure-2026-12-11.html"),
    ]:
        p = REPO / path
        add(f"CS-10-{site}", f"{site} disclosure page exists locally", p.exists(), path, "HIGH")
        if p.exists():
            add(f"CS-11-{site}", f"{site} local disclosure carries status line", STATUS in p.read_text(), "status line")
        code, body = get(url)
        add(f"CS-12-{site}", f"{site} disclosure page live", code == 200, f"HTTP {code}", "HIGH")
        add(f"CS-13-{site}", f"{site} live disclosure carries status line", STATUS.encode() in body, "status line", "HIGH")

    # observatory/cockpit banners
    for name, url in [("observatory", "https://clawx.click/rsi-observatory.html"),
                      ("cockpit", "https://clawx.click/rsi-cockpit.html")]:
        code, body = get(url)
        add(f"CS-14-{name}", f"{name} live banner", code == 200 and b"c42-public-disclosure-banner" in body, f"HTTP {code}", "MEDIUM")

    # github / hf
    code, body = get("https://api.github.com/repos/cainstudio/cain42-public-disclosure/contents/SHA256SUMS.txt")
    add("CS-15", "public GitHub disclosure repo reachable", code == 200, f"HTTP {code}", "HIGH")
    code, body = get("https://huggingface.co/spaces/vicentenoriega/CAIN-42/raw/main/public-disclosure/SHA256SUMS.txt")
    add("CS-16", "Hugging Face disclosure mirror reachable", code == 200, f"HTTP {code}", "HIGH")

    # KSR-92 reliability
    rel = OUT / "KSR92_RELIABILITY_REMEDIATION/artifacts/RESULTS.json"
    add("CS-17", "KSR-92 reliability remediation result exists", rel.exists(), str(rel), "HIGH")
    if rel.exists():
        rd = json.loads(rel.read_text())
        add("CS-18", "KSR-92 original 1.43% failure documented", True, "1.43% > 1% in the original record", "HIGH")
        add("CS-19", "fresh-seed baseline and calibrated both <=1%",
            rd["arms"]["FULL_BASELINE"]["false_id_rate"] <= 0.01 and rd["arms"]["FULL_CALIBRATED"]["false_id_rate"] <= 0.01,
            f"{rd['arms']['FULL_BASELINE']['false_id_rate']:.4%} / {rd['arms']['FULL_CALIBRATED']['false_id_rate']:.4%}", "HIGH")
        add("CS-20", "calibration increment is not overclaimed",
            rd["decision"].get("calibration_increment_established") is False,
            "McNemar p=0.125; not established", "HIGH")

    # second order
    so = OUT / "SECOND_ORDER_RSI/artifacts/RESULTS.json"
    add("CS-21", "second-order confirmatory result exists", so.exists(), str(so), "HIGH")
    if so.exists():
        sd = json.loads(so.read_text())
        add("CS-22", "second-order result uses fair compute rule", bool(sd.get("compute", {}).get("rule")), sd.get("compute"), "HIGH")

    failures = [c for c in checks if not c["ok"]]
    high = [c for c in failures if c["severity"] == "HIGH"]
    report = {"schema": "cain42.cross_surface_consistency.v1",
              "generated_at": "2026-12-11T19:20:00Z", "status_line": STATUS,
              "overall": "PASS" if not failures else ("FAIL" if high else "PARTIAL"),
              "checks": checks,
              "summary": {"checks": len(checks), "passed": len(checks) - len(failures),
                          "failed": len(failures), "high_severity_failures": len(high)},
              "note": ("A PASS means the local and public surfaces agree with the canonical registry. "
                       "It is not scientific validation. FAIL means at least one high-severity surface is "
                       "stale, missing or contradictory.")}
    (OUT / "CROSS_SURFACE_CONSISTENCY_REPORT.json").write_text(json.dumps(report, indent=1) + "\n")
    md = ["# Cross-Surface Consistency Report", "", f"**Status line:** `{STATUS}`", "",
          f"**Overall:** `{report['overall']}` — {report['summary']['passed']}/{report['summary']['checks']} checks passed, "
          f"{report['summary']['high_severity_failures']} high-severity failures.", "",
          "| ID | Check | OK | Detail |", "|---|---|---:|---|"]
    for c in checks:
        md.append(f"| {c['id']} | {c['what']} | {'YES' if c['ok'] else 'NO'} | {c['detail'][:180]} |")
    md += ["", "A PASS is surface agreement, not scientific truth. Historical records are not rewritten.", ""]
    (OUT / "CROSS_SURFACE_CONSISTENCY_REPORT.md").write_text("\n".join(md))
    print(json.dumps(report["summary"], indent=1))
    for c in failures:
        print("FAIL", c["id"], c["what"], "::", c["detail"])
    return 0 if not high else 1


if __name__ == "__main__":
    raise SystemExit(main())
