# DocuSeal — agreements.diallux-ai.com

Self-hosted DocuSeal (open-source document signing) for Diallux AI.
Project source of truth for ops: this file + `AGENTS.md` at the repo root.

## Live

| Item | Value |
|---|---|
| URL | https://agreements.diallux-ai.com |
| Old host | https://legal.agreements.diallux-ai.com → 301 to the new host (links stay valid) |
| Host | Contabo `vmi3804508` / `77.216.163.36` |
| Container port | `127.0.0.1:3010` -> app `:3000` |
| Stack | `deploy/docker-compose.yml` (app + postgres:18) |
| Data | `deploy/pg_data` (Postgres), `deploy/data` (uploads/signed docs) |
| DNS | Porkbun A `agreements` -> `77.216.163.36` (id 610081694); old `legal.agreements` (id 610064835) kept for redirect |
| TLS | Caddy auto-HTTPS; routes committed in `/etc/caddy` git (`0b95d65`) |
| Fork | https://github.com/Cesars-dev/docuseal (local clone is shallow; branch `master`) |

## Current documents

| Document | Template | Submission | State |
|---|---|---|---|
| Master Services Agreement (test) | 1 | 1 | completed (2 signers: drawn + uploaded signature) |
| Statement of Work (test) | 2 | 2 | completed (1 signer; completion redirect tested) |
| Scope of Work — Database Reactivation Campaign (Canada) | 4 | 5 | pending buyer signature (link generated; see `tests/state.json`) |
| Pioneer SOW v1 | 3 | 4 | archived (superseded by template 4) |

The Pioneer template is built from `/home/julio/projects/vps-inbox/DBR_SOW_Pioneer_Canada_v1.md`
(Mac inbox via Mutagen/sshfs). It includes:
- Section 1 client placeholders: legal business name, business address, contact name, contact email.
- Acceptance: authorized signatory, signature, date; the SOW states it becomes binding when signed; effective date = signing date.
- One-time payment of CAD $997.00 at the bottom; after signing the browser redirects to the payment URL.
- No dependency on the “Pioneer Invoice” identity; fee/refund/liability language references the campaign fee.

Regenerate/revise the Pioneer SOW:

```bash
python3 tests/08_make_pioneer_sow.py   # builds tests/fixtures/pioneer_sow.pdf + field coords
python3 tests/09_pioneer_form.py       # uploads a NEW template + submission, prints the signing link
```

`tests/09` intentionally creates a new template per revision; archive the previous one via
`DELETE /api/templates/<id>` and `DELETE /api/submissions/<id>`.

## Credentials (never commit)

All in `deploy/.env` (mode 600):
- `DOCUSEAL_ADMIN_EMAIL` / `DOCUSEAL_ADMIN_PASSWORD` — admin login; mailbox is `admin@diallux-ai.com` (real Dovecot mailbox + forward).
- `DOCUSEAL_API_KEY` — API token for `X-Auth-Token` on `https://agreements.diallux-ai.com/api/...`.
- `RESEND_API_KEY` — SMTP password (Resend SMTP, user `resend`, port 587); from address `admin@diallux-ai.com`.
- `PAYMENT_LINK` — filled by `set-payment-link.sh` (currently empty; test redirect target is `https://diallux-ai.com/`).

## Operations

```bash
cd /home/julio/projects/docuseal
sudo docker compose -f deploy/docker-compose.yml ps
sudo docker compose -f deploy/docker-compose.yml logs -f app
sudo docker compose -f deploy/docker-compose.yml up -d          # apply .env changes
sudo docker compose -f deploy/docker-compose.yml pull && sudo docker compose -f deploy/docker-compose.yml up -d   # upgrade
```

Rails console (runner):

```bash
sudo docker compose -f deploy/docker-compose.yml exec -T app /app/bin/rails runner 'puts User.count' </dev/null
```

## Email

SMTP is Resend (`smtp.resend.com:587`, user `resend`, password = Resend API key). Sender: `admin@diallux-ai.com`.
Verified end-to-end on 2026-12-10: invitation email, provider invitation (sent after the first party completed), and signed-document copies all landed in the local mailboxes and were forwarded via Resend to the owner's Gmail. Post-domain-move invitation links use `https://agreements.diallux-ai.com/s/...`.

## Tests (Playwright, run on the Contabo box)

```bash
cd /home/julio/projects/docuseal
python3 tests/00_setup_admin.py        # first-run admin (idempotent)
python3 tests/01_make_fixtures.py      # mock PDFs + signature PNGs
python3 tests/02_create_templates.py   # upload PDFs via UI, place fields via builder PATCH
python3 tests/03_create_submissions.py # create submissions through the API
python3 tests/04_sign_documents.py     # provider uploads a signature, SOW client draws one
python3 tests/05_resume_sow.py         # resume/complete a partially filled SOW
python3 tests/06_vision_check.py       # OpenAI vision audit of the rendered signed pages
python3 tests/07_domain_check.py       # post-move check: login, email link host, sign, redirect
python3 tests/08_make_pioneer_sow.py   # Pioneer DBR SOW PDF + field coordinates
python3 tests/09_pioneer_form.py       # Pioneer template + buyer submission (prints link)
```

Evidence: `tests/artifacts/` (screenshots, `signed/*.pdf`, rendered page PNGs, `vision_report.json`).
`tests/state.json` holds live submission IDs/slugs/signing links and is gitignored.

Result on 2026-12-10:
- MSA completed by 2 signers (drawn signature + uploaded signature image), signed PDF generated.
- SOW completed by 1 signer (drawn signature); completion redirect landed on the configured target.
- Vision check confirmed client/provider signatures and dates on the MSA and client signature/date on the SOW.
- Domain move re-tested end-to-end (login, email link host, signing, redirect).

## Payment link

DocuSeal's Stripe/PayPal checkout field is a Pro feature; the open-source build redirects the signer after completion instead.
Test submissions use the submission-level `completed_redirect_url` (currently `https://diallux-ai.com/`).

To wire a real link for all future documents:

```bash
./deploy/set-payment-link.sh 'https://your-payment-link'
```

This stores it in `deploy/.env` and sets `preferences.completed_redirect_url` on every template.
API-created submissions can also pass `completed_redirect_url` per submission (as the tests do).

## Notes / limits

- The OSS build has no `POST /api/templates/pdf` route; template creation uploads the PDF through the authenticated UI and places fields via the same PATCH the template builder uses.
- App runs non-multitenant with embedded Redis + Sidekiq inside Puma (as shipped).
- After `restart`/boot the app needs ~60-90s before it answers (Rails + embedded Redis/Sidekiq); 502 during that window is expected.
- Backups: `deploy/pg_data` + `deploy/data` are the state; no scheduled backup yet.
- Domain moved from `legal.agreements.diallux-ai.com` to `agreements.diallux-ai.com` on 2026-12-10; the old host permanently redirects so previously sent links keep working.

## Custom image & customer copy (2026-12-10)

The app runs a locally built image `docuseal-custom:2026-12-10` (compose `build:` context = repo
root) so the customer-facing copy is Diallux-owned: landing page, sign-in reassurance, footers,
emails, meta, PWA. The previous official image is kept as `docuseal-official:rollback-2026-12-10`.

Rebuild after copy/view changes:

```bash
cd /home/julio/projects/docuseal
sudo docker build --progress=plain -t docuseal-custom:2026-12-10 .
sudo docker compose -f deploy/docker-compose.yml up -d
```

Rollback: set the `app` service `image` back to `docuseal-official:rollback-2026-12-10`
(or `docuseal/docuseal:latest`), then `up -d`. Do not `docker compose pull` the app service
while on the custom image. `.dockerignore` excludes `deploy`, `tests`, `plans`, `AGENTS.md`, so
`deploy/.env` and `deploy/pg_data` never enter the build context. Copy checks:
`tests/10_copy_verify.py` (landing/sign-in/mobile screenshots + signing/completed footer +
email footer).

## Session log

### 2026-12-10 — install + domain + signing tests + Pioneer SOW
- Forked `docusealco/docuseal` to `Cesars-dev/docuseal`, deployed on Contabo behind Caddy at `agreements.diallux-ai.com` (Postgres 18, Resend SMTP, admin `admin@diallux-ai.com`).
- Proved SMTP delivery, embedded Sidekiq email jobs, Playwright signing (drawn + uploaded signatures), signed PDF generation, vision audit, and completion redirect.
- Moved the host from `legal.agreements` to `agreements`; old host 301-redirects.
- Built the Pioneer Canada DBR SOW template (client detail placeholders, sign-to-bind, CAD $997 payment box); v2 supersedes v1 and the old template/submission are archived.

### 2026-12-10 — private-platform copy + custom image
- Replaced customer-facing copy with Diallux AI private-platform messaging: landing hero + four cards, sign-in reassurance, footer "Secured by DocuSeal", email footer "Sent securely via DocuSeal — a Diallux AI platform.", meta title/description, PWA description.
- Removed customer-facing open-source/GitHub/cloud-signup advertising from views and the compiled signing bundle (`completed.vue`, i18n keys).
- Built and deployed `docuseal-custom:2026-12-10`; rollback image `docuseal-official:rollback-2026-12-10`.
- Verified with `tests/10_copy_verify.py` + curl: zero "open source"/GitHub on landing and sign-in; footer present once on signing/completed; email footer live; templates/submissions intact.
