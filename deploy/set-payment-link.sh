#!/usr/bin/env bash
# Wire the real payment link into DocuSeal.
# Usage: ./set-payment-link.sh https://buy.stripe.com/...
set -euo pipefail
URL="${1:?usage: $0 <https-url>}"
case "$URL" in https://*) ;; *) echo "must be https://" >&2; exit 2;; esac
cd "$(dirname "$0")"
python3 - "$URL" <<'PY'
import re, sys
p = ".env"
s = open(p).read()
s = re.sub(r"^PAYMENT_LINK=.*$", "PAYMENT_LINK=" + sys.argv[1], s, flags=re.M)
open(p, "w").write(s)
PY
sudo docker compose -f docker-compose.yml exec -T -e PAY_LINK="$URL" app /app/bin/rails runner '
  Template.find_each do |t|
    t.update!(preferences: (t.preferences || {}).merge("completed_redirect_url" => ENV["PAY_LINK"]))
  end
  puts "templates updated: #{Template.count}"
' </dev/null
echo "payment link saved and templates updated"
