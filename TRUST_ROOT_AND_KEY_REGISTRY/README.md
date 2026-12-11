# Trust Root and Key Registry

The trust root and key registry are **external** to the evidence bundle. The
verifier refuses a root that lives inside the bundle.

The example in this directory is an operator test root. It is **not** an
independently witnessed production root. A production root must be:

- published through a channel the operator does not control;
- signed by a root key whose fingerprint is published out of band;
- witnessed by at least one unaffiliated party;
- versioned, with revocation and expiry.

`TSA_CHAIN.pem` is a public TSA certificate chain, not a private key.
