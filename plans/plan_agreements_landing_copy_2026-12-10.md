# DocuSeal customer-facing copy — private platform by Diallux AI

## Meta
- Date: 2026-12-10
- Project root: `/home/julio/projects/docuseal` (Contabo `vmi3804508` / `77.216.163.36`; from the MainVps run `ssh contabo` first)
- Scope: Replace the customer-facing DocuSeal copy on `https://agreements.diallux-ai.com` with Diallux AI's private, legally binding e-signature messaging; remove open-source / GitHub / cloud advertising; keep the existing layout and the DocuSeal name; rebuild the app image; verify end-to-end.
- Status: PLAN ONLY (not started — awaits approval)

## Compaction Context

Condensed context from the 2026-12-10 session. A fresh agent must be able to execute from this plan alone.

- **What exists:** self-hosted DocuSeal on the Contabo box, public at `https://agreements.diallux-ai.com` (old `legal.agreements.diallux-ai.com` 301-redirects). App bound to `127.0.0.1:3010`, Postgres 18, Caddy TLS, Docker compose at `/home/julio/projects/docuseal/deploy/docker-compose.yml`. Fork: `github.com/Cesars-dev/docuseal` (branch `master`, shallow clone). Admin: `admin@diallux-ai.com`; credentials/API token/SMTP key in `/home/julio/projects/docuseal/deploy/.env` (mode 600, gitignored). SMTP: Resend (`smtp.resend.com:587`, user `resend`, password = `RESEND_API_KEY`), sender `admin@diallux-ai.com`.
- **Current documents:** MSA test template 1 / submission 1 completed; SOW test template 2 / submission 2 completed; “Scope of Work — Database Reactivation Campaign (Canada)” template 4 / submission 5 pending buyer signature (live signing link in `/home/julio/projects/docuseal/tests/state.json`, gitignored); old Pioneer template 3 / submission 4 archived. Do not disturb these.
- **Tests:** Playwright runs as root on Contabo; browsers in `/root/.cache/ms-playwright/chromium-1223`; scripts in `/home/julio/projects/docuseal/tests/`; evidence in `tests/artifacts/`. The signing/footer patterns are in `tests/04_sign_documents.py` and `tests/07_domain_check.py`.
- **What the live site shows now (anonymous `/`):** the upstream marketing landing page from `app/views/pages/landing.html.erb` — logo, “DocuSeal”, a version badge linking to GitHub releases, the subtitle “A self-hosted and open-source web platform…”, four cards (Easy to Start / Mobile Optimized / Secure / Open Source with a GitHub link), and the attribution “N documents signed with DocuSeal - open source documents software”. The sign-in page meta title is “DocuSeal | Open Source Document Signing”. Signing pages and emails also carry “open source documents software”.
- **What the owner wants:** keep the DocuSeal name, but stop advertising that it is open source or that it is the upstream project. Rewrite the customer-facing copy (expert copywriter, plain language, zero techno jargon) to give peace of mind: this is Diallux AI’s own self-hosted platform for legally valuable signatures, used in Canada, the United States, the United Kingdom, and Australia. Keep the same layout/squares/blocks; only re-craft the text. The main page is the anonymous landing page at `/`; also fix the sign-in page, signing/completed footers, emails, meta, and PWA manifest.
- **Decisions already made in the session:** keep the DocuSeal name; remove open-source/GitHub/version/cloud-signup messaging; keep the four-card layout (repurpose the fourth card); footer becomes “Secured by DocuSeal”; email footer “Sent securely via DocuSeal — a Diallux AI platform”; no external DocuSeal links in customer footers; custom app image built from the fork (the JS bundle must include the copy changes); no DB/Caddy/DNS changes.
- **Known gate:** `keyhound.sh` flags one upstream false positive at `/home/julio/projects/docuseal/app/javascript/elements/google_drive_file_picker.js:37` (`google-drive-picker-request-oauth`, an event name). The owner confirmed it as a false positive on 2026-12-10. No tracked secrets exist. Any NEW hit = stop and ask.
- **Session close state:** repo `master` @ `4748c08`, pushed to the fork; worktree clean except ignored `deploy/.env`, `deploy/data`, `deploy/pg_data`, `tests/artifacts`, `tests/state.json`. The app is currently running the official `docuseal/docuseal:latest` image.

## Resolved Decisions (DO NOT revisit)

| Decision | Rationale |
|---|---|
| Keep the name “DocuSeal” everywhere | Owner explicitly allowed the name. |
| Remove every customer-facing “open source” claim, GitHub link, version badge, and DocuSeal cloud signup | Owner: do not advertise it is an open-source repo; present it as Diallux AI’s private platform. |
| Keep the existing landing layout and the four-card grid; only replace copy and the two unsuitable icons (`brand_docker` → `certificate`, `brand_github` → `file_check`) | Owner: keep the same squares/blocks of text; just craft them for peace of mind. |
| Main hero copy: private e-signature platform by Diallux AI; agreements that hold up in Canada, US, UK, Australia; complete audit trail | Owner’s regions and legal-value requirement. |
| Four card themes: Built for binding agreements / Sign from anywhere / Private by design / A record you can rely on | Replaces Easy to Start / Mobile / Secure / Open Source; same grid. |
| Footer: “Secured by DocuSeal” (no external link); counter: “N documents signed with DocuSeal” (no external link) | Removes open-source suffix and upstream link while keeping the brand. |
| Email footer: “Sent securely via DocuSeal — a Diallux AI platform.” (no link) | Customer-facing peace of mind; removes upstream open-source text. |
| Meta title: `DocuSeal | Secure, Legally Binding E-Signatures`; meta description as drafted in T1; PWA description “Private, legally binding e-signatures by Diallux AI.” | Remove “open source” from head/PWA. |
| Remove the demo-only “Star on GitHub” and “Create a Free Account” CTAs from `completed.vue`, and the `open_source_documents_software` / `create_a_free_account` JS i18n keys | Not displayed in production but part of the open-source/cloud advertising surface; clean the bundle. |
| Build a custom image `docuseal-custom:2026-12-10` from `/home/julio/projects/docuseal/Dockerfile` | Server-rendered views and compiled webpack assets must both change; the official image cannot be edited persistently. |
| Add `/home/julio/projects/docuseal/.dockerignore` exclusions for `deploy`, `tests`, `plans`, `AGENTS.md` | `deploy/.env` and `deploy/pg_data` must never enter the build context; tests/plans are not needed in the image. |
| Tag the current official image `docuseal-official:rollback-2026-12-10` before switching | One-command rollback. |
| No changes to Postgres data, Caddy, DNS, or the existing templates/submissions | Copy-only deployment; data is live. |
| Legal wording uses “designed around the e-signature laws…” and “records to support your agreements”, never an absolute legal guarantee | Accurate, reassuring, avoids legal-advice overclaiming. |
| English copy only for the landing/sign-in/emails; the app’s language selector and localized form labels remain | Owner targets CA/US/UK/AU; full marketing translations are out of scope. |

## BLOCKED / NEEDS INPUT

| Item | Where to get it |
|---|---|
| Owner approval of this plan and the exact copy below | Owner reply in the new session; do not start the build before approval. |
| None technical | All paths, IDs, commands, and copy are pinned in this plan. |

## Environment & Dependencies

- **Host:** Contabo `vmi3804508`, IPv4 `77.216.163.36`. From the MainVps: `ssh contabo`.
- **Project root:** `/home/julio/projects/docuseal` (git repo, branch `master`).
- **Live URL:** `https://agreements.diallux-ai.com` (old host 301-redirects).
- **App:** `docuseal/docuseal:latest` currently; target custom image `docuseal-custom:2026-12-10`; host port `127.0.0.1:3010`; container port `3000`.
- **Database:** Postgres 18 container `docuseal-postgres-1`, data at `/home/julio/projects/docuseal/deploy/pg_data`; documents at `/home/julio/projects/docuseal/deploy/data`.
- **Compose:** `/home/julio/projects/docuseal/deploy/docker-compose.yml`; env `/home/julio/projects/docuseal/deploy/.env` (mode 600).
- **Docker:** 29.4.0; Compose v5.1.2; root access (`sudo`).
- **Playwright:** system `python3` as root on Contabo; browser `/root/.cache/ms-playwright/chromium-1223`; existing helpers in `/home/julio/projects/docuseal/tests/`.
- **Keyhound:** `/home/julio/projects/keyhound.sh`; known false positive (see Compaction Context).
- **Push:** `GITHUB_TOKEN` in `/home/julio/projects/.env` (name only; never print). Remote `https://github.com/Cesars-dev/docuseal.git`, branch `master`.
- **Templates/submissions:** MSA 1/1, SOW 2/2, Pioneer 4/5; do not modify. API token in `/home/julio/projects/docuseal/deploy/.env` (`DOCUSEAL_API_KEY`), base `https://agreements.diallux-ai.com/api`.
- **Build context:** `/home/julio/projects/docuseal`; Dockerfile `/home/julio/projects/docuseal/Dockerfile`; the build needs GitHub/Docker Hub network access (root is direct; no egress proxy for root).
- **Build time:** expect 10–25 minutes (webpack + Ruby bundle + font/pdfium/model downloads). Use a long timeout and log to `/tmp/docuseal-build-2026-12-10.log`.

## Architecture (one block diagram)

```
Internet
   |
   v
Caddy (TLS, agreements.diallux-ai.com; /etc/caddy git)
   |
   v
docuseal-app-1 (custom image, 127.0.0.1:3010 -> :3000)
   |                         |
   v                         v
postgres:18             /data/docuseal (uploads + signed docs)
   ^
   |
docuseal-postgres-1

Anonymous GET /  -> Rails -> app/views/pages/landing.html.erb (server-rendered)
Signing GET /s/<slug> -> server shell + compiled Vue assets (completed.vue, i18n.js)
Email: app -> smtp.resend.com:587 -> admin@diallux-ai.com mailbox + Resend forward
```

## File Map

| File (absolute path) | What changes | New/Edit |
|---|---|---|
| `/home/julio/projects/docuseal/app/views/pages/landing.html.erb` | Full copy rewrite: badge, hero, trust line, four cards, icons, disclaimer; remove version/GitHub badge | Edit |
| `/home/julio/projects/docuseal/app/views/devise/sessions/new.html.erb` | Add sign-in reassurance line + trust line | Edit |
| `/home/julio/projects/docuseal/app/views/shared/_powered_by.html.erb` | Footer “Secured by DocuSeal”; counter without open-source/upstream link | Edit |
| `/home/julio/projects/docuseal/app/views/shared/_email_attribution.html.erb` | “Sent securely via DocuSeal — a Diallux AI platform.” | Edit |
| `/home/julio/projects/docuseal/app/views/layouts/_head_tags.html.erb` | New fallback title | Edit |
| `/home/julio/projects/docuseal/app/views/shared/_meta.html.erb` | New title/description; remove `twitter:creator`/`twitter:site` | Edit |
| `/home/julio/projects/docuseal/app/views/pwa/manifest.json.erb` | New PWA description | Edit |
| `/home/julio/projects/docuseal/app/javascript/submission_form/completed.vue` | Remove demo GitHub/free-account CTAs + imports; attribution “Secured by DocuSeal” | Edit |
| `/home/julio/projects/docuseal/app/javascript/submission_form/i18n.js` | Delete `open_source_documents_software` and `create_a_free_account` keys (all locales) | Edit |
| `/home/julio/projects/docuseal/config/locales/i18n.yml` | Delete dead `open_source_documents_software` and `sent_using_product_name_open_source_software_html` keys (all locales) | Edit |
| `/home/julio/projects/docuseal/.dockerignore` | Append `deploy`, `tests`, `plans`, `AGENTS.md` | Edit |
| `/home/julio/projects/docuseal/deploy/docker-compose.yml` | App service: `build` context + `image: docuseal-custom:2026-12-10` | Edit |
| `/home/julio/projects/docuseal/tests/10_copy_verify.py` | New Playwright verification script (landing/sign-in/signing/completed) | New |
| `/home/julio/projects/docuseal/deploy/README.md` | Document the custom image, build/rollback, copy changes, date | Edit |
| `/home/julio/projects/docuseal/AGENTS.md` | Note the custom image and copy ownership | Edit |
| `/home/julio/projects/docuseal/plans/plan_agreements_landing_copy_2026-12-10.md` | This plan | New |

## Deploy Rules

- Run every command on the Contabo box. From the MainVps, prefix each command with `ssh contabo` or open a shell with `ssh contabo`.
- Work from `/home/julio/projects/docuseal`; the repo is `master`.
- **Never** edit `/etc/caddy/Caddyfile`, DNS, `deploy/pg_data`, `deploy/data`, or `deploy/.env` in this plan. No DB migrations.
- **Never** edit the running container. All copy changes go into the source and the custom image.
- **Secret safety:** before building, confirm `/home/julio/projects/docuseal/.dockerignore` contains `deploy`, `tests`, `plans`, `AGENTS.md`; `deploy/.env` must not be in the build context. If the build context transfer is larger than ~100 MB, stop — the `.dockerignore` is wrong.
- Tag the current official image before switching: `sudo docker tag docuseal/docuseal:latest docuseal-official:rollback-2026-12-10`.
- Build: `sudo docker build --progress=plain -t docuseal-custom:2026-12-10 /home/julio/projects/docuseal > /tmp/docuseal-build-2026-12-10.log 2>&1`. Check the exit code and tail the log.
- Deploy: `sudo docker compose -f deploy/docker-compose.yml up -d`; wait ~90 s; the app warms up slowly (502 during boot is expected).
- Rollback (if needed): set the app service `image` back to `docuseal/docuseal:latest` (or `docuseal-official:rollback-2026-12-10`), then `sudo docker compose -f deploy/docker-compose.yml up -d`.
- Do not run `docker compose pull` for the `app` service after switching to the local custom image.
- After deploy, run `bash /home/julio/projects/keyhound.sh /home/julio/projects/docuseal`; the only allowed hit is the owner-confirmed upstream false positive. Any new hit = STOP and ask.
- Commit docs and code to `master`; push to `Cesars-dev/docuseal` with the token from `/home/julio/projects/.env` (never print it).

## Tasks (in order)

### T1 — Rewrite the customer-facing copy (server-rendered)

Goal: landing page, sign-in page, footer, email footer, meta, PWA.

Files:
- `/home/julio/projects/docuseal/app/views/pages/landing.html.erb`
- `/home/julio/projects/docuseal/app/views/devise/sessions/new.html.erb`
- `/home/julio/projects/docuseal/app/views/shared/_powered_by.html.erb`
- `/home/julio/projects/docuseal/app/views/shared/_email_attribution.html.erb`
- `/home/julio/projects/docuseal/app/views/layouts/_head_tags.html.erb`
- `/home/julio/projects/docuseal/app/views/shared/_meta.html.erb`
- `/home/julio/projects/docuseal/app/views/pwa/manifest.json.erb`

Commands (full):
```bash
cd /home/julio/projects/docuseal
# edit the seven files with the exact copy below
```

Landing page: replace the entire file with:

```erb
<section class="flex items-center justify-center">
  <div class="py-10 mx-auto max-w-7xl">
    <div class="max-w-xl mx-auto">
      <div class="text-center">
        <div class="relative flex flex-col items-center">
          <%= render 'shared/logo', width: '100', height: '100' %>
          <h1 class="text-6xl font-bold mt-4 mb-4">DocuSeal</h1>
          <span class="badge badge-outline badge-lg block mx-auto">Private signing platform by Diallux AI</span>
        </div>
        <h2 class="mt-4 mb-4 text-lg text-center text-gray-600">
          Sign with confidence. DocuSeal is Diallux AI's private e-signature platform for agreements that need to hold up — in Canada, the United States, the United Kingdom, and Australia.
        </h2>
        <p class="mb-16 text-base text-center text-gray-500">
          Every signature is backed by a complete audit trail: who signed, when, and exactly what they agreed to.
        </p>
      </div>
    </div>
    <div class="grid grid-cols-1 gap-12 md:gap-10 md:grid-cols-2">
      <div class="card bg-base-200"><div class="card-body"><div class="text-center transition-all">
        <div class="inline-block p-4 mb-4 -mt-16 bg-base-content rounded-full"><%= svg_icon('certificate', class: 'w-10 h-10 text-base-100') %></div>
        <h3 class="mb-4 text-2xl font-semibold">Built for binding agreements</h3>
        <p class="text-base text-gray-500">Designed around the e-signature laws that apply in Canada, the United States, the United Kingdom, and Australia — with consent, disclosure, and a complete signing record built in.</p>
      </div></div></div>
      <div class="card bg-base-200"><div class="card-body"><div class="text-center transition-all">
        <div class="inline-block p-4 mb-4 -mt-16 bg-base-content rounded-full"><%= svg_icon('devices', class: 'w-10 h-10 text-base-100') %></div>
        <h3 class="mb-4 text-2xl font-semibold">Sign from anywhere</h3>
        <p class="text-base text-gray-500">Your clients open a secure link and sign on their phone, tablet, or computer. No account, no app, no printing.</p>
      </div></div></div>
      <div class="card bg-base-200"><div class="card-body"><div class="text-center transition-all">
        <div class="inline-block p-4 mb-4 -mt-16 bg-base-content rounded-full"><%= svg_icon('shield_check', class: 'w-10 h-10 text-base-100') %></div>
        <h3 class="mb-4 text-2xl font-semibold">Private by design</h3>
        <p class="text-base text-gray-500">Hosted and operated by Diallux AI on our own infrastructure. Your documents stay under our control and are never used for advertising or resold.</p>
      </div></div></div>
      <div class="card bg-base-200"><div class="card-body"><div class="text-center transition-all">
        <div class="inline-block p-4 mb-4 -mt-16 bg-base-content rounded-full"><%= svg_icon('file_check', class: 'w-10 h-10 text-base-100') %></div>
        <h3 class="mb-4 text-2xl font-semibold">A record you can rely on</h3>
        <p class="text-base text-gray-500">Every completed document includes a detailed audit trail — signer details, timestamps, IP address, and a document fingerprint — so you can prove what was signed.</p>
      </div></div></div>
    </div>
    <p class="mt-10 text-center text-sm text-gray-500">E-signature requirements vary by agreement and jurisdiction. DocuSeal gives you the records to support yours.</p>
  </div>
</section>
<%= render 'shared/attribution', with_counter: true %>
```

Sign-in page: add immediately after the `<h1 …><%= t('sign_in') %></h1>` line:

```erb
<p class="text-center text-gray-600 mt-2 mb-8">Secure access to Diallux AI's private signing platform.</p>
```

and after `<%= render 'devise/shared/links' %>` add:

```erb
<p class="text-center text-sm text-gray-500 mt-8">Legally binding signatures · Full audit trail · Canada · US · UK · Australia</p>
```

`_powered_by.html.erb`: replace the entire file with:

```erb
<div class="text-center px-2">
  <% if local_assigns[:with_counter] %>
    <% count = CompletedSubmitter.distinct.count(:submission_id) %>
    <% if count > 1 %>
      <%= count %> documents signed with DocuSeal
    <% else %>
      Secured by DocuSeal
    <% end %>
  <% else %>
    Secured by DocuSeal
  <% end %>
</div>
```

`_email_attribution.html.erb`: replace the entire file with:

```erb
<p>
  ---
</p>
<p>
  Sent securely via DocuSeal — a Diallux AI platform.
</p>
```

`_head_tags.html.erb`: replace the title expression with:

```erb
<%= turbo_native_app? ? content_for(:native_title) : (content_for(:html_title) || (signed_in? ? 'DocuSeal' : 'DocuSeal | Secure, Legally Binding E-Signatures')) %>
```

`_meta.html.erb`: replace the `title` and `description` assignments with:

```erb
<% title = content_for(:html_title) || (signed_in? ? 'DocuSeal' : 'DocuSeal | Secure, Legally Binding E-Signatures') %>
<% description = content_for(:html_description) || "Diallux AI's private e-signature platform for legally binding documents, with a complete audit trail. Built for Canada, the United States, the United Kingdom, and Australia." %>
```

and delete these two lines:

```erb
<meta name="twitter:creator" content="@docusealco">
<meta name="twitter:site" content="@docusealco">
```

`manifest.json.erb`: replace the description with:

```json
"description": "Private, legally binding e-signatures by Diallux AI.",
```

Verification:
```bash
cd /home/julio/projects/docuseal
grep -n "open source\|Open Source\|github.com/docusealco\|docuseal.com" app/views/pages/landing.html.erb app/views/shared/_powered_by.html.erb app/views/shared/_email_attribution.html.erb app/views/layouts/_head_tags.html.erb app/views/shared/_meta.html.erb app/views/pwa/manifest.json.erb
# expected: no output
git diff --stat
```

### T2 — Clean the compiled JS surfaces

Goal: remove the demo GitHub/free-account CTAs, the upstream attribution link, and the open-source/cloud i18n strings from the signing bundle.

Files:
- `/home/julio/projects/docuseal/app/javascript/submission_form/completed.vue`
- `/home/julio/projects/docuseal/app/javascript/submission_form/i18n.js`
- `/home/julio/projects/docuseal/config/locales/i18n.yml`

Commands:
```bash
cd /home/julio/projects/docuseal
# edit completed.vue:
#  - delete the two <a v-if="isDemo"> blocks (GitHub “Star on Github” and “Create a Free Account”)
#  - remove IconBrandGithub and IconLogin from the import line
#  - replace the attribution block with:
#    <div v-if="attribution" class="text-center mt-4">Secured by DocuSeal</div>
# edit i18n.js: delete every line containing open_source_documents_software or create_a_free_account
# edit config/locales/i18n.yml: delete every line containing open_source_documents_software or sent_using_product_name_open_source_software_html
```

Verification:
```bash
cd /home/julio/projects/docuseal
grep -rn "open source\|open_source_documents_software\|create_a_free_account\|IconBrandGithub\|IconLogin\|docuseal.com/start\|github.com/docusealco" app/javascript/submission_form app/views config/locales
# expected: no output except the deferred e-sign disclosure link in signature_step.vue (see Deferred)
grep -n "esign-disclosure" app/javascript/submission_form/signature_step.vue
```

### T3 — Docker build context + compose

Goal: build a reproducible custom image without leaking `deploy/.env` or copying data.

Files:
- `/home/julio/projects/docuseal/.dockerignore`
- `/home/julio/projects/docuseal/deploy/docker-compose.yml`

Commands:
```bash
cd /home/julio/projects/docuseal
printf '\ndeploy\ntests\nplans\nAGENTS.md\n' >> .dockerignore
# edit deploy/docker-compose.yml app service:
#   app:
#     build:
#       context: ..
#       dockerfile: Dockerfile
#     image: docuseal-custom:2026-12-10
sudo docker compose -f deploy/docker-compose.yml config >/dev/null
```

Verification:
```bash
cd /home/julio/projects/docuseal
grep -nE '^(deploy|tests|plans|AGENTS\.md)$' .dockerignore
grep -n -A4 '^  app:' deploy/docker-compose.yml
# confirm deploy/.env is not in the build context: deploy/ is ignored as a whole
```

### T4 — Build and deploy the custom image

Goal: replace the running official image with the custom copy.

Commands (long; use a long timeout):
```bash
cd /home/julio/projects/docuseal
sudo docker tag docuseal/docuseal:latest docuseal-official:rollback-2026-12-10
sudo docker build --progress=plain -t docuseal-custom:2026-12-10 /home/julio/projects/docuseal > /tmp/docuseal-build-2026-12-10.log 2>&1
echo "build exit: $?"
tail -30 /tmp/docuseal-build-2026-12-10.log
sudo docker image inspect docuseal-custom:2026-12-10 --format '{{.Id}} {{.Size}}'
sudo docker compose -f deploy/docker-compose.yml up -d
```

Wait for boot:
```bash
for i in $(seq 1 15); do
  code=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3010/up || true)
  echo "t=$((i*8))s local:$code"
  [ "$code" = "200" ] && break
  sleep 8
done
sudo docker inspect docuseal-app-1 --format '{{.Config.Image}}'
```

Verification:
- `sudo docker inspect docuseal-app-1 --format '{{.Config.Image}}'` → `docuseal-custom:2026-12-10`
- `curl -s -o /dev/null -w "%{http_code}\n" https://agreements.diallux-ai.com/up` → `200`
- `sudo docker compose -f deploy/docker-compose.yml ps` → app up, postgres healthy
- If the build fails, STOP. The running official container is untouched until `up -d`; report `/tmp/docuseal-build-2026-12-10.log`.

### T5 — Verify the copy and the signing/email flows

Goal: prove the customer sees the private-platform copy everywhere and nothing regressed.

Commands:
```bash
cd /home/julio/projects/docuseal
curl -s https://agreements.diallux-ai.com/ > /tmp/landing.html
grep -ci "open source" /tmp/landing.html          # 0
grep -ci "github" /tmp/landing.html              # 0
grep -o "<title>[^<]*" /tmp/landing.html          # new title
grep -o "Private signing platform by Diallux AI" /tmp/landing.html
grep -o "Built for binding agreements" /tmp/landing.html
curl -s https://agreements.diallux-ai.com/sign_in > /tmp/signin.html
grep -ci "open source" /tmp/signin.html           # 0
grep -o "Secure access to Diallux AI's private signing platform." /tmp/signin.html
curl -s https://agreements.diallux-ai.com/manifest | python3 -c "import sys,json; print(json.load(sys.stdin)['description'])"
```

Playwright (new script `/home/julio/projects/docuseal/tests/10_copy_verify.py`):
- Use the Playwright pattern from `/home/julio/projects/docuseal/tests/04_sign_documents.py`.
- Capture desktop (`1440x1000`) and mobile (`390x844`) screenshots of `/` and a `/sign_in` screenshot into `/home/julio/projects/docuseal/tests/artifacts/landing_copy_2026-12-10/`.
- Assert the landing body contains `Private signing platform by Diallux AI`, `Built for binding agreements`, `Sign from anywhere`, `Private by design`, `A record you can rely on`; contains no `open source`, `GitHub`, or `docuseal.com`.
- Click the `Sign In` link and assert the sign-in page loads.

Signing/completed footer test:
- Create a throwaway submission from template 2 via `POST https://agreements.diallux-ai.com/api/submissions` with `send_email: false`, one submitter (`role: Client`, name `Copy Check`, email `admin@diallux-ai.com`), no redirect.
- Sign it with Playwright using the flow from `tests/04_sign_documents.py` (fill name, draw signature, Set Today, COMPLETE).
- Assert the completed page contains `Secured by DocuSeal` and no `open source`, `GitHub`, `Create a Free Account`.
- If the footer appears twice, keep exactly one (remove the duplicate from the Vue attribution or the server partial; the expected end state is one `Secured by DocuSeal` line).
- Archive the throwaway submission with `DELETE /api/submissions/<id>`.

Email footer test:
- Create a throwaway submission from template 2 with `send_email: true` to `admin@diallux-ai.com`.
- Wait for the newest file in `/var/mail/virtual/admin/new/`; assert the body contains `Sent securely via DocuSeal — a Diallux AI platform.` and no `open source`.
- Archive the submission.

Data intact:
```bash
TOKEN=$(grep -m1 '^DOCUSEAL_API_KEY=' /home/julio/projects/docuseal/deploy/.env | cut -d= -f2-)
curl -s -H "X-Auth-Token: $TOKEN" -H "Accept: application/json" https://agreements.diallux-ai.com/api/templates?limit=10 | python3 -c "import sys,json; d=json.load(sys.stdin); print([(t['id'], t['name']) for t in d['data']])"
curl -s -H "X-Auth-Token: $TOKEN" -H "Accept: application/json" https://agreements.diallux-ai.com/api/submissions?limit=10 | python3 -c "import sys,json; d=json.load(sys.stdin); print([(s['id'], s['status']) for s in d['data']])"
```

### T6 — Docs, secret scan, commit, push

Goal: leave the repo clean and the fork current.

Files:
- `/home/julio/projects/docuseal/deploy/README.md` — add the custom image build/rollback, the new image tag, the copy change summary, and a 2026-12-10 session-log entry.
- `/home/julio/projects/docuseal/AGENTS.md` — note the custom image and that customer-facing copy is Diallux-owned.

Commands:
```bash
cd /home/julio/projects/docuseal
# update the two docs
git status --short
git add -A
git -c user.name='julio' -c user.email='julio@local' commit -m "feat: private-platform customer copy + custom DocuSeal image"
bash /home/julio/projects/keyhound.sh /home/julio/projects/docuseal
# expected: only the owner-confirmed upstream google-drive-picker-request-oauth false positive
TOKEN=$(grep -m1 '^GITHUB_TOKEN=' /home/julio/projects/.env | cut -d= -f2-)
AUTH=$(printf 'x-access-token:%s' "$TOKEN" | base64 -w0)
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=http.extraheader GIT_CONFIG_VALUE_0="AUTHORIZATION: basic $AUTH" git push origin master
git rev-parse HEAD
git ls-remote origin refs/heads/master
git status --short
```

## Validation Plan (end-to-end)

1. **Rendered landing** — `https://agreements.diallux-ai.com/` contains the new hero/cards; zero occurrences of `open source`, `GitHub`, `docuseal.com`; title is `DocuSeal | Secure, Legally Binding E-Signatures`.
2. **Sign-in** — `https://agreements.diallux-ai.com/sign_in` contains the reassurance line; zero `open source`; login works.
3. **Meta/PWA** — description matches the new text; `/manifest` description is “Private, legally binding e-signatures by Diallux AI.”
4. **Mobile/desktop** — Playwright screenshots at 1440x1000 and 390x844 show the four cards with the new copy and no overflow.
5. **Signing footer** — a throwaway submission shows `Secured by DocuSeal` on the signing/completed pages; no `open source`/GitHub/cloud CTA.
6. **Email footer** — a throwaway invitation email contains “Sent securely via DocuSeal — a Diallux AI platform.” and no `open source`.
7. **Data intact** — templates 1, 2, 4 and submissions 1, 2, 5 are unchanged; the custom image is running; Postgres healthy.
8. **Rollback available** — `docuseal-official:rollback-2026-12-10` exists; the compose image can be switched back.
9. **Repo** — worktree clean, keyhound only the known false positive, `master` pushed to `Cesars-dev/docuseal`.

## Deferred / Not In This Plan

| Item | Why |
|---|---|
| Replace the e-signature disclosure link in `/home/julio/projects/docuseal/app/javascript/submission_form/signature_step.vue` (`https://www.docuseal.com/esign-disclosure`) | Needs a Diallux-hosted disclosure page/URL; the owner must provide it. It is a legal disclosure link, not an open-source claim. |
| Translate the new marketing copy into every locale | Owner targets CA/US/UK/AU; English copy first. The app language selector and form labels stay. |
| Admin dashboard copy | Internal-only surface; not customer-facing. |
| Legal review of the claims | The copy uses “designed around…” and “records to support…”; a lawyer should review before high-stakes use. |
| OG/preview image, favicon, email template redesign | The DocuSeal name is kept; only copy is in scope. |
| Real payment link | Separate owner input; the current placeholder redirect stays. |
| Removing upstream `README.md`/license references | Not customer-facing; the repository must keep its license. |
