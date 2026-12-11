# Provenance-Aware Failure Memory

Rule: an unverified memory is advisory only. It cannot grant authority.
Promotion requires a different identity's signature bound to the raw evidence.

Run:

```bash
cd claude_session
python3 -m pytest -q
```

Result: **7/7 passed**. Properties: provisional memory is not a lesson;
self-verification is refused; another identity can verify; bad evidence is
refused; evidence drift demotes; tamper is detected; duplicates are handled and
an entry can be superseded.

The second-order experiment independently found that removing failure memory
improves performance by 0.065 (Holm p=0.0438). The negative result is preserved.
