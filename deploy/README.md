# DocuSeal — legal.agreements.diallux-ai.com

Self-hosted DocuSeal (open-source document signing) for Diallux AI.

## Live

| Item | Value |
|---|---|
| URL | https://agreements.diallux-ai.com |
| Host | Contabo `vmi3804508` / `77.216.163.36` |
| Container port | `127.0.0.1:3010` -> app `:3000` |
| Stack | `deploy/docker-compose.yml` (app + postgres:18) |
| Data | `deploy/pg_data` (Postgres), `deploy/data` (uploads/signed docs) |
| DNS | Porkbun A `agreements` -> `77.216.163.36` (id 610081694); old `legal.agreements` (id 610064835) kept as 301 redirect |
| TLS | Caddy auto-HTTPS; routes committed in `/etc/caddy` git (`0b95d65`) |
| Fork | https://github.com/Cesars-dev/docuseal (clone is `--depth 1`) |

## Credentials (never commit)

All in `deploy/.env` (mode 600):
- `DOCUSEAL_ADMIN_EMAIL` / `DOCUSEAL_ADMIN_PASSWORD` — admin login; mailbox is `admin@diallux-ai.com` (real Dovecot mailbox + forward).
- `DOCUSEAL_API_KEY` — API token for `X-Auth-Token` on `https://legal.agreements.diallux-ai.com/api/...`.
- `RESEND_API_KEY` — SMTP password (Resend SMTP, user `resend`, port 587); from address `admin@diallux-ai.com`.
- `PAYMENT_LINK` — filled by `set-payment-link.sh`.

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
Verified end-to-end on 2026-12-10: invitation email, provider invitation (sent after the first party completed), and signed-document copies all landed in the local mailboxes and were forwarded via Resend to the owner's Gmail.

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
```

Evidence: `tests/artifacts/` (screenshots, `signed/*.pdf`, rendered page PNGs, `vision_report.json`).

Result on 2026-12-10:
- MSA submission completed by 2 signers (drawn signature + uploaded signature image), signed PDF generated.
- SOW submission completed by 1 signer (drawn signature); completion redirected to the configured payment URL.
- Vision check confirmed both client and provider signatures and dates on the MSA, and the client signature/date on the SOW.

## Payment link

DocuSeal's Stripe/PayPal checkout field is a Pro feature; the open-source build redirects the signer after completion instead.
The SOW test submission used the submission-level `completed_redirect_url` and landed on the target site after signing.

To wire a real link for all future documents:

```bash
./deploy/set-payment-link.sh 'https://your-payment-link'
```

This stores it in `deploy/.env` and sets `preferences.completed_redirect_url` on every template. API-created submissions can also pass `completed_redirect_url` per submission (as the tests do).

## Notes / limits

- The OSS build has no `POST /api/templates/pdf` route; `tests/02_create_templates.py` uploads the PDF through the authenticated UI and places fields via the same PATCH the template builder uses.
- App runs non-multitenant with embedded Redis + Sidekiq inside Puma (as shipped).
- After `restart`/boot the app needs ~60-90s before it answers (Rails + embedded Redis/Sidekiq); 502 during that window is expected.
- Backups: `deploy/pg_data` + `deploy/data` are the state; no scheduled backup yet.
- Domain moved from `legal.agreements.diallux-ai.com` to `agreements.diallux-ai.com` on 2026-12-10; the old host permanently redirects so previously sent links keep working.
