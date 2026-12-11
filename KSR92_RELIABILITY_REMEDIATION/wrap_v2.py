#!/usr/bin/env python3
"""Wrap the KSR92R reliability run as a v2 evidence bundle.

* PREREGISTRATION.json is the exact file timestamped by Sectigo at 19:02:13Z.
* RUN_RECORD.json binds raw and statistics hashes and is timestamped now.
* Signed by the production publisher and seal-signer keys (private keys never
  leave /root/.cain-trust-root-v2). No independent replicator exists, so the
  bundle declares required_mode "provenance"; scientific mode must DENY.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization

HERE = Path(__file__).resolve().parent
ART = HERE / "artifacts"
OUT = HERE / "V2_BUNDLE"
PRIV = Path("/root/.cain-trust-root-v2")
EXP = "KSR92R-REL-2026-12-11"
DOMAIN = "cain42.evidence.v2"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def key(name):
    return serialization.load_pem_private_key((PRIV / f"{name}.pem").read_bytes(), None)


def sign(k, payload):
    return base64.b64encode(k.sign(canon(payload))).decode()


def gentime(tsr):
    txt = subprocess.run(["openssl", "ts", "-reply", "-in", str(tsr), "-text"], capture_output=True,
                         text=True).stdout
    line = [l for l in txt.splitlines() if l.startswith("Time stamp:")][0]
    t = datetime.strptime(line.split(": ", 1)[1].replace(" GMT", "").strip(), "%b %d %H:%M:%S %Y")
    return t.replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    if OUT.exists():
        raise SystemExit("V2_BUNDLE exists; refusing to overwrite (append-only)")
    (OUT / "payload").mkdir(parents=True)
    shutil.copy(ART / "PREREGISTRATION.json", OUT / "PREREGISTRATION.json")
    shutil.copy(ART / "PREREGISTRATION.tsr", OUT / "payload" / "prereg.tsr")
    raw = json.loads((ART / "RAW_RESULTS.json").read_text())
    rows = []
    for L in raw["lineages"]:
        for g in L["gens"]:
            for k, r in enumerate(g["heldout"]):
                rows.append({"arm": L["arm"], "seed": L["seed"], "gen": g["gen"], "task": k,
                             "family": r["family"], "false_id": int(r["false_id"]), "correct": int(r["correct"]),
                             "norm_cost": r["norm_cost"]})
    (OUT / "payload" / "raw_results.json").write_text(json.dumps({"schema": "cain42.ksr92r.rows.v1",
                                                                  "rows": rows}) + "\n")
    shutil.copy(ART / "RAW_RESULTS.json", OUT / "payload" / "raw_lineages.json")
    shutil.copy(ART / "RESULTS.json", OUT / "payload" / "statistics.json")
    fin = datetime.fromtimestamp((ART / "RAW_RESULTS.json").stat().st_mtime, timezone.utc)
    start = fin - timedelta(seconds=float(raw["wall_seconds"]))
    run = {"experiment_id": EXP, "started_at": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "finished_at": fin.strftime("%Y-%m-%dT%H:%M:%SZ"), "seeds": list(range(5000, 5020)),
           "arms": ["FULL_BASELINE", "FULL_CALIBRATED", "TASK_SPECIFIC_FIT"],
           "raw_sha256": sha_file(OUT / "payload" / "raw_results.json"),
           "raw_lineages_sha256": sha_file(OUT / "payload" / "raw_lineages.json"),
           "statistics_sha256": sha_file(OUT / "payload" / "statistics.json"),
           "times_source": "started_at = RAW_RESULTS.json mtime minus recorded wall_seconds; self-reported",
           "model_calls": 0, "api_usd": 0}
    (OUT / "RUN_RECORD.json").write_text(json.dumps(run, indent=1) + "\n")
    q = HERE / "run.tsq"
    subprocess.run(["openssl", "ts", "-query", "-data", str(OUT / "RUN_RECORD.json"), "-sha256", "-cert",
                    "-out", str(q)], check=True, capture_output=True)
    req = urllib.request.Request("https://timestamp.sectigo.com", data=q.read_bytes(),
                                 headers={"Content-Type": "application/timestamp-query"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        (OUT / "payload" / "run.tsr").write_bytes(resp.read())
    q.unlink()
    tokens = [{"kind": "prereg", "format": "rfc3161", "time": gentime(OUT / "payload/prereg.tsr"),
               "token_file": "payload/prereg.tsr", "experiment_id": EXP},
              {"kind": "run", "format": "rfc3161", "time": gentime(OUT / "payload/run.tsr"),
               "token_file": "payload/run.tsr", "experiment_id": EXP}]
    (OUT / "TIMESTAMPS.json").write_text(json.dumps({"schema": "cain42.timestamps.v2", "tokens": tokens},
                                                    indent=1) + "\n")
    names = sorted(["PREREGISTRATION.json", "RUN_RECORD.json"] +
                   [p.relative_to(OUT).as_posix() for p in (OUT / "payload").iterdir()])
    entries = [{"name": n, "sha256": sha_file(OUT / n), "bytes": (OUT / n).stat().st_size} for n in names]
    (OUT / "MANIFEST.json").write_text(json.dumps({"schema": "cain42.manifest.v2", "experiment_id": EXP,
                                                   "files": entries}, indent=1) + "\n")
    lvl = [hashlib.sha256(b"\x00" + canon(e)).digest() for e in entries]
    while len(lvl) > 1:
        if len(lvl) % 2:
            lvl = lvl + [lvl[-1]]
        lvl = [hashlib.sha256(b"\x01" + lvl[i] + lvl[i + 1]).digest() for i in range(0, len(lvl), 2)]
    root = lvl[0].hex()
    (OUT / "MERKLE_ROOT.txt").write_text(root + "\n")
    index = {"schema": "cain42.index.v2", "experiment_id": EXP, "merkle_root": root,
             "manifest_sha256": sha_file(OUT / "MANIFEST.json"), "raw_sha256": run["raw_sha256"],
             "statistics_sha256": run["statistics_sha256"], "required_mode": "provenance",
             "files": names}
    (OUT / "INDEX.json").write_text(json.dumps(index, indent=1) + "\n")
    payload = {"domain": DOMAIN, "experiment_id": EXP, "merkle_root": root,
               "index_sha256": sha_file(OUT / "INDEX.json"), "prereg_sha256": sha_file(OUT / "PREREGISTRATION.json"),
               "raw_sha256": run["raw_sha256"], "statistics_sha256": run["statistics_sha256"],
               "run_record_sha256": sha_file(OUT / "RUN_RECORD.json"), "required_mode": "provenance"}
    (OUT / "SIGNATURES.json").write_text(json.dumps({"schema": "cain42.signatures.v2", "signatures": [
        {"key_id": "cain42/publisher/2026-12", "role": "publisher", "payload": payload,
         "signature_b64": sign(key("publisher-2026-12"), payload)}]}, indent=1) + "\n")
    seal = {"seal_label": "V2-PROVENANCE-SEAL-KSR92R-REL", "verdict": "ALLOWED", "authorizes": True,
            "bundle_merkle_root": root, "experiment_id": EXP, "signed_by": "cain42/seal-signer/2026-12"}
    seal["signature_b64"] = sign(key("seal-signer-2026-12"), {k: seal[k] for k in
                                 ("seal_label", "verdict", "authorizes", "bundle_merkle_root", "experiment_id")})
    (OUT / "OMEGA_SEAL.json").write_text(json.dumps(seal, indent=1) + "\n")
    print(root, tokens)


if __name__ == "__main__":
    main()
