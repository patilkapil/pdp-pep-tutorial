# PDP and PEP with OpenID AuthZEN

POC showcasing how a Policy Enforcement Point (PEP) asks two Policy Decision Points (OpenFGA and Cerbos) the question using the OpenID AuthZEN Authorization API, through the "Acme Rewards" coupon story.

- `docs/index.html`: the explainer page with the animated walkthrough (open it in a browser)
- `openfga/`: OpenFGA setup (who is entitled to a coupon)
- `cerbos/`: Cerbos setup (where a coupon can be redeemed)
- `local_pep/pep.py`: a local PEP that asks both PDPs

Setup: copy `.env.example` to `.env`, fill in your own values, and never commit `.env`. See the README in `openfga/` and `cerbos/` to start each PDP, then run `python local_pep/pep.py`.

This project was built with the help of Claude Code.
