# AGENTS.md — DocuSeal (agreements.diallux-ai.com)

Local source of truth for this project. Start with `deploy/README.md` (live URL, credentials,
operations, tests, session log).

## What this is

Self-hosted [DocuSeal](https://github.com/docusealco/docuseal) (open-source e-sign) for Diallux AI.
Fork: `github.com/Cesars-dev/docuseal` (branch `master`). Deployment files live in `deploy/`;
Playwright test/automation scripts live in `tests/`.

## Live

- URL: https://agreements.diallux-ai.com (old `legal.agreements.diallux-ai.com` 301-redirects)
- Host: Contabo `77.216.163.36`, app bound to `127.0.0.1:3010`, Caddy vhost
- Stack: `deploy/docker-compose.yml` (custom image `docuseal-custom:2026-12-10` built from this repo + postgres:18; rollback image `docuseal-official:rollback-2026-12-10`)
- State: `deploy/pg_data` (DB), `deploy/data` (documents)
- Admin: `admin@diallux-ai.com`; credentials/API token/SMTP key in `deploy/.env` (mode 600, gitignored)

## Run / operate

```bash
cd /home/julio/projects/docuseal
sudo docker compose -f deploy/docker-compose.yml ps
sudo docker compose -f deploy/docker-compose.yml logs -f app
sudo docker compose -f deploy/docker-compose.yml up -d
```

App warm-up after restart is ~60-90s; 502 during boot is normal.

## Documents

- MSA test template 1 / submission 1: completed (2 signers).
- SOW test template 2 / submission 2: completed.
- Scope of Work — Database Reactivation Campaign (Canada) template 4 / submission 5: pending buyer signature.
- Pioneer SOW v1 template 3 / submission 4: archived.
- Regenerate the Pioneer SOW: `tests/08_make_pioneer_sow.py` then `tests/09_pioneer_form.py` (prints a new signing link).

## Customer-facing copy

All customer-facing copy (landing, sign-in, footers, emails, meta, PWA) is Diallux-owned and ships
inside `docuseal-custom:2026-12-10`. Edit the views/JS in this repo, rebuild the image, then
`up -d`; do not edit the running container. Verification: `tests/10_copy_verify.py`.

## Gotchas

- OSS build has no PDF-creation API (`POST /api/templates/pdf` absent); upload via the authenticated UI and PATCH the builder fields (see `tests/02_create_templates.py`, `tests/09_pioneer_form.py`).
- Live signing links/IDs are in `tests/state.json` (gitignored); never commit them.
- Payment: Stripe/PayPal checkout is Pro-only; use `completed_redirect_url` (submission-level or template preference) with `deploy/set-payment-link.sh`.
- Template preferences are not in the builder PATCH whitelist; update them via `rails runner` (the payment script does this).
