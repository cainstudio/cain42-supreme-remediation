#!/usr/bin/env python3
"""Offline record-level reproduction runner for the 2026-12-11 package.

Copies the payload to a temporary directory, runs the published verifiers and
analysers there, and prints a machine-readable result. It never modifies the
package payload.
"""
from __future__ import annotations
import json, pathlib, shutil, subprocess, sys, tempfile

BASE = pathlib.Path(__file__).resolve().parent
PAY = BASE / "payload"
PY = sys.executable


def run(cmd, cwd, timeout=600):
    cp = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return {"cmd": " ".join(map(str, cmd)), "returncode": cp.returncode,
            "stdout_tail": cp.stdout.strip().splitlines()[-8:],
            "stderr_tail": cp.stderr.strip().splitlines()[-8:]}


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="cain-repro-", dir="/tmp/opencode"))
    shutil.copytree(PAY, tmp / "payload")
    p = tmp / "payload"
    out = {"schema": "cain42.reproduction_output.v1", "payload_manifest": str(BASE / "PAYLOAD_MANIFEST.json"),
           "steps": []}
    try:
        # 1 KSR-81R artifact verifier
        out["steps"].append({"name": "KSR-81R verifier", **run([PY, "-I", "verify_ksr81r_offline.py", "."],
                                                               p / "records/ksr81r")})
        # 2 KSR-92R reanalysis
        r = run([PY, "run_reliability.py", "analyse"], p / "records/ksr92r")
        out["steps"].append({"name": "KSR-92R reanalysis", **r})
        rel = json.loads((p / "records/ksr92r/artifacts/RESULTS.json").read_text())
        out["ksr92r"] = {"baseline_false_id": rel["arms"]["FULL_BASELINE"]["false_id_rate"],
                         "calibrated_false_id": rel["arms"]["FULL_CALIBRATED"]["false_id_rate"],
                         "decision": rel["decision"]}
        # 3 second-order reanalysis
        r = run([PY, "run_second_order.py", "analyse"], p / "records/second_order")
        out["steps"].append({"name": "second-order reanalysis", **r})
        so = json.loads((p / "records/second_order/artifacts/RESULTS.json").read_text())
        out["second_order"] = so["primary"]
        # 4 V2 provenance ALLOW
        r = run([PY, "-I", str(p / "tools/verify_v2.py"), str(p / "records/second_order_v2_bundle"),
                 "--trust-root", str(p / "trust_root/TRUST_ROOT.json"),
                 "--key-registry", str(p / "trust_root/KEY_REGISTRY.json"),
                 "--root-pubkey", str(p / "trust_root/ROOT_PUBKEY.txt"), "--mode", "provenance",
                 "--json-out", str(p / "v2_prov.json")],
                p / "records/second_order")
        out["steps"].append({"name": "V2 provenance", **r})
        doc = json.loads((p / "v2_prov.json").read_text()) if (p / "v2_prov.json").exists() else {"verdict": "PARSE_ERROR"}
        out["v2_provenance"] = doc.get("verdict")
        # 5 V2 scientific DENY
        r = run([PY, "-I", str(p / "tools/verify_v2.py"), str(p / "records/second_order_v2_bundle"),
                 "--trust-root", str(p / "trust_root/TRUST_ROOT.json"),
                 "--key-registry", str(p / "trust_root/KEY_REGISTRY.json"),
                 "--root-pubkey", str(p / "trust_root/ROOT_PUBKEY.txt"), "--mode", "scientific",
                 "--json-out", str(p / "v2_sci.json")],
                p / "records/second_order")
        out["steps"].append({"name": "V2 scientific", **r})
        doc = json.loads((p / "v2_sci.json").read_text()) if (p / "v2_sci.json").exists() else {"verdict": "PARSE_ERROR"}
        out["v2_scientific"] = doc.get("verdict")
        ok = (out["steps"][0]["returncode"] == 0 and out["ksr92r"]["baseline_false_id"] <= 0.01
              and out["ksr92r"]["calibrated_false_id"] <= 0.01
              and out["second_order"]["verdict"] == "NO_SECOND_ORDER_GAIN"
              and out["v2_provenance"] == "ALLOW" and out["v2_scientific"] == "DENY")
        out["overall"] = "MATCH" if ok else "DISCREPANCY"
        print(json.dumps(out, indent=1))
        (BASE / "REPRODUCTION_OUTPUT.json").write_text(json.dumps(out, indent=1) + "\n")
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
