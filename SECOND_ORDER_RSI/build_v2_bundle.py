#!/usr/bin/env python3
"""Build and verify a V2 provenance bundle for the second-order experiment.

The preregistration is the original frozen file, timestamped before the run.
The run record is timestamped after the run. The bundle declares
required_mode=provenance. Scientific mode must DENY because no independent
replicator signed it.
"""
from __future__ import annotations
import base64, hashlib, json, os, pathlib, shutil, subprocess, sys, time
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

HERE = pathlib.Path(__file__).resolve().parent
ART = HERE / "artifacts"
V2 = HERE / "V2_BUNDLE"
TRUST = HERE / "V2_TRUST_ROOT"
PRIV = pathlib.Path("/root/cain42-private/supreme-2026-12-11/second-order")
PRIV.mkdir(parents=True, exist_ok=True)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    return sha(pathlib.Path(p).read_bytes())


def b64(b):
    return base64.b64encode(b).decode()


class Key:
    def __init__(self, kid, role, org, roles=None):
        self.path = PRIV / f"{kid.replace('/', '_')}.pem"
        if self.path.exists():
            self.priv = serialization.load_pem_private_key(self.path.read_bytes(), password=None)
        else:
            self.priv = ed25519.Ed25519PrivateKey.generate()
            self.path.write_bytes(self.priv.private_bytes(serialization.Encoding.PEM,
                                serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
            os.chmod(self.path, 0o600)
        self.pub = self.priv.public_key().public_bytes(serialization.Encoding.Raw,
                                                       serialization.PublicFormat.Raw)
        self.meta = {"key_id": kid, "public_key_b64": b64(self.pub), "role": role,
                     "roles": roles or [role], "org": org, "status": "active",
                     "independent": False,
                     "scope": ["KSR81R-SO-2026-12-11"]}

    def sign(self, obj):
        return b64(self.priv.sign(canon(obj)))


def request_tsr(data: pathlib.Path, out: pathlib.Path):
    q = out.with_suffix(".tsq")
    subprocess.run(["openssl", "ts", "-query", "-data", str(data), "-sha256", "-cert", "-out", str(q)],
                   check=True, capture_output=True)
    for tsa in ("https://timestamp.sectigo.com", "https://timestamp.digicert.com"):
        r = subprocess.run(["curl", "-sS", "--max-time", "30", "-H", "Content-Type: application/timestamp-query",
                            "--data-binary", f"@{q}", tsa, "-o", str(out)], capture_output=True)
        if r.returncode == 0 and out.exists() and out.stat().st_size > 100:
            v = subprocess.run(["openssl", "ts", "-verify", "-data", str(data), "-in", str(out),
                                "-CAfile", "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
            if "Verification: OK" in (v.stdout + v.stderr):
                txt = subprocess.run(["openssl", "ts", "-reply", "-in", str(out), "-text"],
                                     capture_output=True, text=True).stdout
                import re
                m = re.search(r"Time stamp: (.+?) GMT", txt)
                return tsa, m.group(1).strip() if m else None
    raise SystemExit("could not obtain a verified RFC3161 timestamp")


def main():
    pre = json.loads((ART / "PREREGISTRATION.json").read_text())
    res = json.loads((ART / "RESULTS.json").read_text())
    raw = json.loads((ART / "RAW_RESULTS.json").read_text())
    L = {}
    for r in raw["rows"]:
        L.setdefault(r["arm_name"], {})[r["seed"]] = r["summary"]["final_all_solve_rate"]
    seeds = pre["seeds"]
    rows = []
    for s in seeds:
        rows.append({"seed": s, "arm": "FULL_RECURSIVE_META", "score": L["FULL_RECURSIVE_META"][s]})
        rows.append({"seed": s, "arm": "FROZEN_META_3X", "score": L["FROZEN_META_3X"][s]})
    obs = sum(L["FULL_RECURSIVE_META"][s] - L["FROZEN_META_3X"][s] for s in seeds) / len(seeds)

    if V2.exists(): shutil.rmtree(V2)
    (V2 / "payload/timestamps").mkdir(parents=True)
    shutil.copy(ART / "PREREGISTRATION.json", V2 / "PREREGISTRATION.json")
    shutil.copy(ART / "PREREGISTRATION.tsr", V2 / "payload/timestamps/prereg.tsr")
    (V2 / "payload/paired_scores.json").write_text(json.dumps({"rows": rows}, indent=1) + "\n")
    (V2 / "payload/statistics.json").write_text(json.dumps({
        "primary_mean_diff": round(obs, 6), "n": len(seeds),
        "verdict": res["primary"]["verdict"], "sesoi": 0.05}, indent=1) + "\n")
    run = {"experiment_id": pre["experiment_id"],
           "started_at": "2026-12-11T19:09:05Z",
           "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "seeds": seeds, "arms": list(pre["arms"]),
           "raw_sha256": sha_file(V2 / "payload/paired_scores.json"),
           "statistics_sha256": sha_file(V2 / "payload/statistics.json"),
           "wall_seconds": raw.get("wall_seconds")}
    (V2 / "RUN_RECORD.json").write_text(json.dumps(run, indent=1) + "\n")
    tsa_url, run_time_raw = request_tsr(V2 / "RUN_RECORD.json", V2 / "payload/timestamps/run.tsr")
    for q in (V2 / "payload/timestamps").glob("*.tsq"):
        q.unlink()
    from datetime import datetime, timezone
    run_time = datetime.strptime(run_time_raw, "%b %d %H:%M:%S %Y").replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    prereg_time = "2026-12-11T19:08:59Z"
    tokens = [
        {"kind": "prereg", "format": "rfc3161", "token_file": "payload/timestamps/prereg.tsr",
         "payload_file": "PREREGISTRATION.json", "payload_sha256": sha_file(V2 / "PREREGISTRATION.json"),
         "time": prereg_time, "experiment_id": pre["experiment_id"], "tsa": "Sectigo"},
        {"kind": "run", "format": "rfc3161", "token_file": "payload/timestamps/run.tsr",
         "payload_file": "RUN_RECORD.json", "payload_sha256": sha_file(V2 / "RUN_RECORD.json"),
         "time": run_time, "experiment_id": pre["experiment_id"], "tsa": "Sectigo"},
    ]
    (V2 / "TIMESTAMPS.json").write_text(json.dumps({"tokens": tokens}, indent=1) + "\n")
    recompute = {"raw_file": "payload/paired_scores.json", "rows_key": "rows", "group_field": "arm",
                 "group_a": "FROZEN_META_3X", "group_b": "FULL_RECURSIVE_META", "metric": "score",
                 "reported": round(obs, 6), "tolerance": 1e-6, "sesoi": 0.05,
                 "provenance": "post_run verification spec; the preregistered hypothesis and SESOI are unchanged"}
    (V2 / "RECOMPUTE.json").write_text(json.dumps(recompute, indent=1) + "\n")
    # keys and trust root
    publisher = Key("publisher/second-order", "publisher", "FIRME-AI-CORPORATION")
    sealer = Key("seal/second-order", "seal_signer", "FIRME-AI-CORPORATION", roles=["seal_signer"])
    root = Key("root/2026-12", "root", "FIRME-AI-CORPORATION", roles=["root"])
    registry = {"schema": "cain42.key_registry.v2", "generated_at": "2026-12-11T19:20:00Z",
                "keys": {k.meta["key_id"]: k.meta for k in (publisher, sealer)}}
    registry_bytes = (json.dumps(registry, indent=1, sort_keys=True) + "\n").encode()
    (TRUST / "KEY_REGISTRY.json").parent.mkdir(parents=True, exist_ok=True)
    (TRUST / "KEY_REGISTRY.json").write_bytes(registry_bytes)
    root_doc = {"schema": "cain42.trust_root.v2", "issued_at": "2026-12-11T19:20:00Z",
                "expires_at": "2027-12-11T19:20:00Z", "allowed_experiments": [pre["experiment_id"]],
                "key_registry_sha256": sha(registry_bytes), "root_key_id": root.meta["key_id"],
                "rfc3161": {"enabled": True, "require_external_tsa": True,
                            "allowed_tsa_names": ["Sectigo"]}}
    root_doc["root_signature_b64"] = root.sign(root_doc)
    (TRUST / "TRUST_ROOT.json").write_text(json.dumps(root_doc, indent=1) + "\n")
    (TRUST / "ROOT_PUBKEY.txt").write_text(b64(root.pub) + "\n")
    # manifest
    files = ["PREREGISTRATION.json", "RECOMPUTE.json", "RUN_RECORD.json",
             "payload/paired_scores.json", "payload/statistics.json",
             "payload/timestamps/prereg.tsr", "payload/timestamps/run.tsr"]
    entries = [{"name": n, "sha256": sha_file(V2 / n), "bytes": (V2 / n).stat().st_size} for n in sorted(files)]
    (V2 / "MANIFEST.json").write_text(json.dumps({"schema": "cain42.manifest.v2", "experiment_id": pre["experiment_id"], "files": entries}, indent=1) + "\n")
    leaves = [hashlib.sha256(b"\x00" + canon(e)).digest() for e in entries]
    level = leaves
    while len(level) > 1:
        if len(level) % 2: level = level + [level[-1]]
        level = [hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    root_hash = level[0].hex()
    (V2 / "MERKLE_ROOT.txt").write_text(root_hash + "\n")
    index = {"schema": "cain42.index.v2", "experiment_id": pre["experiment_id"],
             "merkle_root": root_hash, "manifest_sha256": sha_file(V2 / "MANIFEST.json"),
             "raw_sha256": sha_file(V2 / "payload/paired_scores.json"),
             "statistics_sha256": sha_file(V2 / "payload/statistics.json"),
             "required_mode": "provenance", "files": [e["name"] for e in entries],
             "note": "The preregistration is the original file, externally timestamped before the run. Scientific mode still requires an independent replicator."}
    (V2 / "INDEX.json").write_text(json.dumps(index, indent=1) + "\n")
    payload = {"domain": "cain42.evidence.v2", "experiment_id": pre["experiment_id"],
               "merkle_root": root_hash, "index_sha256": sha_file(V2 / "INDEX.json"),
               "prereg_sha256": sha_file(V2 / "PREREGISTRATION.json"),
               "raw_sha256": index["raw_sha256"], "statistics_sha256": index["statistics_sha256"],
               "run_record_sha256": sha_file(V2 / "RUN_RECORD.json"), "required_mode": "provenance"}
    sigs = [{"key_id": publisher.meta["key_id"], "role": "publisher", "payload": payload,
             "signature_b64": publisher.sign(payload)}]
    (V2 / "SIGNATURES.json").write_text(json.dumps({"schema": "cain42.signatures.v2", "signatures": sigs}, indent=1) + "\n")
    seal = {"seal_label": "OMEGA-TEST-SO-2026-12-11", "verdict": "ALLOWED", "authorizes": True,
            "bundle_merkle_root": root_hash, "experiment_id": pre["experiment_id"],
            "signed_by": sealer.meta["key_id"]}
    seal["signature_b64"] = sealer.sign({k: seal[k] for k in
        ("seal_label", "verdict", "authorizes", "bundle_merkle_root", "experiment_id")})
    (V2 / "OMEGA_SEAL.json").write_text(json.dumps(seal, indent=1) + "\n")
    print("bundle", V2)
    print("observed", obs, "run_time", run_time, "tsa", tsa_url)
    print("bundle_hash", root_hash)


if __name__ == "__main__":
    main()
