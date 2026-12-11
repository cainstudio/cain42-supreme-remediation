# Fail-Closed Verifier V2

Clean-room verifier. It does not import CAIN application code.

Usage:

```bash
python3 -I verify_v2.py <bundle> \
  --trust-root TRUST_ROOT.json \
  --key-registry KEY_REGISTRY.json \
  --root-pubkey ROOT_PUBKEY.txt \
  --mode {artifact,provenance,scientific}
```

Exit 0 = ALLOW, 1 = DENY, 2 = blocked. Unknown/error/missing/downgrade = DENY.

Stages: structure, authenticity, provenance, reproducibility, replication, seal.
Scientific mode requires an independent replicator; without one it is DENY.

Tested by `../ADVERSARIAL_FORGERY_TEST_SUITE/attack_suite.py` (31/31) and
`mutation_fuzz.py` (720 mutations, 0 unexpected allows). This is a self-test, not
an external security review.
