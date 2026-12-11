# Reproducibility checklist

Record every item. If an item is not checked, say why.

- [ ] I used my own machine, not a CAIN-controlled host.
- [ ] I recorded OS, architecture, CPU, Python and package versions.
- [ ] I recorded the exact commit or package SHA-256 I reviewed.
- [ ] I verified `PAYLOAD_MANIFEST.json` against the files.
- [ ] I ran `python3 run_reproduction.py` and saved the full output.
- [ ] KSR-81R verifier returned 15/15.
- [ ] KSR-92R reanalysis reproduced both false-ID rates and the decision.
- [ ] Second-order reanalysis returned `NO_SECOND_ORDER_GAIN`.
- [ ] V2 provenance returned ALLOW.
- [ ] V2 scientific returned DENY (no independent replicator).
- [ ] I re-ran at least one experiment from a copy (not in place).
- [ ] I kept the raw logs and hashed them.
- [ ] I checked the negative results and the ablations.
- [ ] I stated what I did **not** verify.
- [ ] I signed my report with my own key.
- [ ] I published my public key through a channel I control.
- [ ] I published a conflict-of-interest declaration.
- [ ] I did not accept payment for an "independent" review.

## Independence declaration

I have no employment, equity, contract, advisory, co-authorship, payment or
close personal relationship with CAIN-42 or FIRME AI CORPORATION.

Name:
Organisation:
Date:
Public key:
Signature:
