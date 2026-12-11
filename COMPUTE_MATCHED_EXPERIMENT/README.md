# Compute-Matched Experiment

`run_pilot.py` is the two-seed compute-matching pilot for the KSR-81R
second-order test. It measured FULL at ~24.6k eval_ops and FROZEN_META_3X at
~23.6k.

`soc1.py` is a separate powered 60-seed second-order test on the KSR-92 engine,
with a future-drand seed commitment and an RFC 3161 preregistration. If it
completes, its result is recorded in `artifacts/RESULTS.json` and must be
reported separately from the 20-seed KSR-81R result. Do not merge the two into a
single pass.
