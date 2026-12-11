# Independent Cross-Domain Transfer Benchmark

Five domains with independent generators and deterministic ground truth:
formal math, algorithm design, software debugging, constraint solving, causal
reasoning.

Run:

```bash
python3 benchmark.py
```

`BASELINE_RESULTS.json` records a domain solver and a random baseline. The
causal rule scores 0.583, worse than random 0.667 — a preserved baseline
failure. CAIN's micro-IR engine is **NOT TESTED** here; it is not a general
solver for these domains. No transfer claim is made.
