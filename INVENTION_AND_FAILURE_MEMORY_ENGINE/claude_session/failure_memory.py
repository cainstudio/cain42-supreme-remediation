#!/usr/bin/env python3
"""Governed failure memory.

An entry records what failed, why, the wrong assumption, interventions tried,
which worked, and whether the lesson generalised. Rules:

* Every entry is hash-chained (SHA-256) and signed (Ed25519) by its author.
* A new entry is PROVISIONAL. It becomes VERIFIED only when a DIFFERENT
  identity attaches a verification that cites re-runnable evidence (path +
  sha256 that matches on disk). Self-verification is refused.
* Only VERIFIED entries may be returned as `lessons()`; PROVISIONAL entries
  are visible but never authoritative.
* No entry grants authority: every read carries grants_authority=False.
* An entry can be superseded (append-only), never edited or deleted.
"""
from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


REQUIRED = {"id", "what_failed", "why", "wrong_assumption", "interventions", "effective",
            "ineffective", "generalises", "scope", "evidence"}


@dataclass
class Identity:
    name: str
    key: ed25519.Ed25519PrivateKey

    @property
    def pub_b64(self):
        return base64.b64encode(self.key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()

    def sign(self, payload):
        return base64.b64encode(self.key.sign(canon(payload))).decode()


class FailureMemory:
    def __init__(self, path: Path, base: Path):
        self.path, self.base = Path(path), Path(base)
        self.records = []
        if self.path.exists():
            self.records = [json.loads(l) for l in self.path.read_text().splitlines() if l.strip()]

    def _append(self, rec):
        rec["prev"] = self.records[-1]["hash"] if self.records else "0" * 64
        rec["hash"] = sha(canon({k: v for k, v in rec.items() if k != "hash"}))
        self.records.append(rec)
        with self.path.open("a") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
        return rec

    def _evidence_ok(self, ev):
        for e in ev:
            p = (self.base / e["path"]).resolve()
            if not p.is_file() or sha(p.read_bytes()) != e["sha256"]:
                return False, f"evidence mismatch: {e['path']}"
        return bool(ev), "ok" if ev else "no evidence"

    def record(self, who: Identity, entry: dict):
        missing = REQUIRED - set(entry)
        if missing:
            raise ValueError(f"missing fields {sorted(missing)}")
        if any(r["kind"] == "entry" and r["body"]["id"] == entry["id"] for r in self.records):
            raise ValueError("duplicate id; supersede instead")
        body = dict(entry)
        return self._append({"kind": "entry", "author": who.name, "author_pub": who.pub_b64, "body": body,
                             "sig": who.sign(body)})

    def verify(self, who: Identity, entry_id: str, note: str, evidence: list):
        e = next((r for r in self.records if r["kind"] == "entry" and r["body"]["id"] == entry_id), None)
        if e is None:
            raise ValueError("unknown entry")
        if e["author"] == who.name or e["author_pub"] == who.pub_b64:
            raise PermissionError("self-verification refused")
        ok, why = self._evidence_ok(evidence)
        if not ok:
            raise ValueError(why)
        body = {"entry_id": entry_id, "entry_hash": e["hash"], "note": note, "evidence": evidence}
        return self._append({"kind": "verification", "author": who.name, "author_pub": who.pub_b64,
                             "body": body, "sig": who.sign(body)})

    def supersede(self, who: Identity, entry_id: str, reason: str):
        body = {"entry_id": entry_id, "reason": reason}
        return self._append({"kind": "supersede", "author": who.name, "author_pub": who.pub_b64,
                             "body": body, "sig": who.sign(body)})

    def chain_ok(self):
        prev = "0" * 64
        for r in self.records:
            if r["prev"] != prev or r["hash"] != sha(canon({k: v for k, v in r.items() if k != "hash"})):
                return False
            pub = ed25519.Ed25519PublicKey.from_public_bytes(base64.b64decode(r["author_pub"]))
            pub.verify(base64.b64decode(r["sig"]), canon(r["body"]))
            prev = r["hash"]
        return True

    def status(self, entry_id):
        sup = any(r["kind"] == "supersede" and r["body"]["entry_id"] == entry_id for r in self.records)
        if sup:
            return "SUPERSEDED"
        e = next(r for r in self.records if r["kind"] == "entry" and r["body"]["id"] == entry_id)
        ver = [r for r in self.records if r["kind"] == "verification" and r["body"]["entry_id"] == entry_id
               and r["body"]["entry_hash"] == e["hash"] and r["author"] != e["author"]
               and self._evidence_ok(r["body"]["evidence"])[0]]
        return "VERIFIED" if ver else "PROVISIONAL"

    def read(self):
        return [{"id": r["body"]["id"], "status": self.status(r["body"]["id"]), "body": r["body"],
                 "grants_authority": False, "executable": False}
                for r in self.records if r["kind"] == "entry"]

    def lessons(self):
        """Only independently verified, non-superseded lessons. Never authoritative."""
        return [x for x in self.read() if x["status"] == "VERIFIED"]
