#!/usr/bin/env python3
"""Create the CAIN-42 v2 trust root and key registry (production, not test keys).

Private keys are written to /root/.cain-trust-root-v2/ with mode 0600 and are
never placed in this directory or in any evidence bundle. Only public keys,
fingerprints, roles, scopes and status are published here.

Honest limit: the root public key is generated and published by the same
operator that publishes evidence. Until an unaffiliated party publishes the
root fingerprint it observed (out of band), "external pinning" is FALSE.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

HERE = Path(__file__).resolve().parent
PRIV = Path("/root/.cain-trust-root-v2")
CHAIN_SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else None


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def b64(b):
    return base64.b64encode(b).decode()


def load_or_make(name: str) -> ed25519.Ed25519PrivateKey:
    PRIV.mkdir(mode=0o700, exist_ok=True)
    p = PRIV / f"{name}.pem"
    if p.exists():
        return serialization.load_pem_private_key(p.read_bytes(), None)
    k = ed25519.Ed25519PrivateKey.generate()
    p.write_bytes(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                  serialization.NoEncryption()))
    os.chmod(p, 0o600)
    return k


def pub_raw(k):
    return k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def main() -> int:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    root = load_or_make("root-2026-12")
    pub = load_or_make("publisher-2026-12")
    seal = load_or_make("seal-signer-2026-12")
    experiments = ["KSR92R-REL-2026-12-11"]
    keys = {}
    for kid, k, role, roles in (("cain42/publisher/2026-12", pub, "publisher", ["publisher"]),
                                ("cain42/seal-signer/2026-12", seal, "seal_signer", ["seal_signer"])):
        raw = pub_raw(k)
        keys[kid] = {"key_id": kid, "algorithm": "Ed25519", "public_key_b64": b64(raw),
                     "sha256_fingerprint": hashlib.sha256(raw).hexdigest(), "role": role, "roles": roles,
                     "org": "FIRME AI CORPORATION", "status": "active", "independent": False,
                     "scope": experiments, "not_before": "2026-12-11T00:00:00Z",
                     "not_after": "2027-12-11T00:00:00Z"}
    # No independent replicator is registered: none exists. Scientific mode will DENY.
    registry = {"schema": "cain42.key_registry.v2", "generated_at": now, "keys": keys,
                "independent_replicators": [],
                "historical_keys_note": ("Signatures made before 2026-12-11 under earlier CAIN-42 keys are not "
                                         "covered by this root; v2 DENIES them until re-attested.")}
    rb = canon(registry) + b"\n"
    (HERE / "KEY_REGISTRY.json").write_bytes(rb)
    rfc = None
    if CHAIN_SRC and CHAIN_SRC.is_file():
        shutil.copy(CHAIN_SRC, HERE / "TSA_CHAIN.pem")
        rfc = {"enabled": True, "require_external_tsa": True, "chain_file": "TSA_CHAIN.pem",
               "chain_sha256": hashlib.sha256((HERE / "TSA_CHAIN.pem").read_bytes()).hexdigest(),
               "allowed_tsa_names": ["Sectigo Public Time Stamping Signer"],
               "anchor": "operating-system CA store (USERTrust RSA root), not supplied by CAIN"}
    rootraw = pub_raw(root)
    doc = {"schema": "cain42.trust_root.v2", "issued_at": now, "expires_at": "2027-12-11T00:00:00Z",
           "allowed_experiments": experiments, "key_registry_sha256": hashlib.sha256(rb).hexdigest(),
           "root_key_id": "cain42/root/2026-12", "root_sha256_fingerprint": hashlib.sha256(rootraw).hexdigest(),
           "external_pinning": False,
           "external_pinning_note": ("No unaffiliated party has published this root fingerprint. A reviewer "
                                     "should record the fingerprint they observe from at least two channels.")}
    if rfc:
        doc["rfc3161"] = rfc
    doc["root_signature_b64"] = b64(root.sign(canon(doc)))
    (HERE / "TRUST_ROOT.json").write_text(json.dumps(doc, indent=1) + "\n")
    (HERE / "ROOT_PUBKEY.txt").write_text(b64(rootraw) + "\n")
    print(json.dumps({"root_fingerprint": doc["root_sha256_fingerprint"],
                      "keys": {k: v["sha256_fingerprint"] for k, v in keys.items()}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
