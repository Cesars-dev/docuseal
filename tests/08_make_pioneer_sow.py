import json, os
from playwright.sync_api import sync_playwright
from common import artifacts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")
W, H = 210.0, 297.0

def frac(x, y, w, h, page):
    return {"x": round(x/W, 4), "y": round(y/H, 4), "w": round(w/W, 4), "h": round(h/H, 4), "page": page}

def sections(items):
    out = []
    for title, bullets in items:
        out.append(f'<h3>{title}</h3>')
        out.append('<ul>' + ''.join(f'<li>{b}</li>' for b in bullets) + '</ul>')
    return ''.join(out)

page1 = """
<div class="brand"><div class="logo">Diallux<span> AI</span></div><div class="meta">diallux-ai.com &middot; legal@diallux-ai.com</div></div>
<h1>Scope of Work — Database Reactivation Campaign</h1>
<div class="meta sub">Diallux AI &middot; Database Reactivation Program &middot; diallux-ai.com</div>
<div class="intro">This Scope of Work ("SOW") sets out the services, compliance requirements, timeline and performance guarantee for the Database Reactivation Campaign. It forms the agreement together with the Pioneer Invoice.</div>
""" + sections([
 ("1. The Basics", [
   "<b>Provider:</b> Diallux AI (“Provider”), a trade name (DBA) of Julio Cesar Martin del Campo Romo, sole proprietor.",
   "<b>Client:</b> the customer named on the Pioneer Invoice.",
   "<b>Effective date:</b> the date of the Pioneer Invoice (or the date it is paid, if later).",
   "This SOW and the Pioneer Invoice are the agreement. The invoice identifies the Client and the fee.",
 ]),
 ("2. What We Do", [
   "Register the <b>A2P 10DLC campaign in the Client's name</b> — we handle the brand and campaign registration end to end, done for you, not a DIY checklist.",
   "Write the <b>reactivation offer and SMS copy</b> for the Client's campaign.",
   "Send the <b>SMS blast to the Client's own customer list</b>, promoting the Client's service.",
   "Handle replies and drive responses into <b>booked estimates on the Client's calendar</b>.",
   "Send a delivery summary with message volume and booking results.",
 ]),
 ("3. Compliance", [
   "The campaign runs <b>fully compliant with Canadian telecom laws</b>, including Canada's Anti-Spam Legislation (CASL) and carrier messaging rules.",
   "<b>Client warranty:</b> every contact on the list provided has a <b>business relationship with the Client within at least the last 24 months</b> (24 months or newer), supporting consent to receive commercial electronic messages. The Client confirms this warranty before the first message is sent.",
   "The campaign includes required sender identification and a working <b>opt-out (STOP)</b> mechanism, and opt-outs are honored immediately.",
   "Provider never asks for or stores Client passwords. The campaign runs in the Client's name with the Client as the registered brand.",
 ]),
 ("4. Access and Handoff", [
   "One short <b>5–10 minute call</b> to collect the <b>business credentials and business details</b> needed for the A2P registration (legal business name, business address, contact details, website, and list/consent confirmation).",
   "The Client provides the customer list and confirms the warranty in Section 3.",
   "Provider registers the campaign and confirms approval to the Client in writing.",
 ]),
 ("5. Timeline", [
   "The clock starts when the <b>A2P 10DLC campaign is approved</b>.",
   "The clock <b>pauses</b> if the Client has not provided the business credentials, the customer list, or the consent warranty — it resumes when everything is in.",
   "Total performance window: <b>60 days</b> from campaign approval, split as described in Section 6.",
 ]),
])

page2 = sections([
 ("6. Performance Guarantee", [
   "<b>Target:</b> at least <b>10 booked estimates</b> — an estimate booked on the Client's own calendar. Replies, leads, or calls that are not booked on the calendar do not count toward the target.",
   "<b>Days 1–30 (paid window):</b> if the 10 booked estimates are not reached within the first 30 days, Provider <b>keeps working at no additional fee</b>.",
   "<b>Days 31–60 (free-work window):</b> Provider continues the campaign for another 30 days at <b>zero cost</b> to reach the target.",
   "<b>Refund:</b> if fewer than 10 booked estimates are achieved by <b>day 60</b>, Provider <b>refunds the fee paid under the Pioneer Invoice</b>.",
   "The 60-day window pauses if the Client removes access, changes the calendar, or stops supplying what is needed — it resumes when access and materials are restored.",
   "The target is based on the Client's list, offer, and the reasonable grounds confirmed on the call. It is not a promise of revenue or close rate. Any performance claim is based on adequate and proper testing or reasonable grounds as required by applicable law.",
   "This guarantee is in addition to, and does not exclude, any right or remedy the Client may have under applicable consumer protection law.",
 ]),
 ("7. What We Need From You", [
   "Take the 5–10 minute call and provide the <b>business credentials and details</b> for the A2P registration.",
   "Provide the <b>customer list</b> and confirm the 24-month business-relationship warranty in Section 3.",
   "Keep the calendar open for booking and keep access in place while we work until the target is met.",
 ]),
])

page3 = sections([
 ("8. Miscellaneous", [
   "Service does not include: Google Ads spend, website design, social media, review generation, or guarantees of specific rankings or revenue amounts.",
   "The Client is the registered brand and sender of the campaign; Provider operates it on the Client's behalf.",
   "If access, credentials, or materials are not provided, delivery and the guarantee clock wait.",
 ]),
 ("9. Governing Law and Liability", [
   "This SOW is governed by the laws of the Province of Ontario and the federal laws of Canada applicable in Ontario. The parties submit to the non-exclusive jurisdiction of the courts of Ontario.",
   "Nothing in this SOW excludes, restricts or modifies any right, remedy, warranty or condition that cannot lawfully be excluded, restricted or modified under applicable law, including under the Consumer Protection Act, 2002 (Ontario) where applicable, and the Competition Act (Canada).",
   "To the maximum extent permitted by law, Provider's total liability under this SOW is limited to the fee paid under the Pioneer Invoice. This cap does not apply to fraud, willful misconduct, gross negligence, or any liability that cannot lawfully be limited.",
   "This SOW and the Pioneer Invoice may be accepted, signed and communicated electronically. Electronic signatures and electronic documents are valid under the Electronic Commerce Act, 2000 (Ontario) and applicable federal law.",
 ]),
])

acceptance = """
<div class="accept">
  <h3>Acceptance</h3>
  <div class="accept-note">The Client accepts this SOW by signing below and paying the Pioneer Invoice. To claim the refund, the Client must show from their calendar that fewer than 10 estimates were booked within the 60-day window defined in Section 6.</div>
  <div class="sigrow">
    <div class="sigcol">
      <div class="sigtitle">Client — the customer named on the Pioneer Invoice</div>
      <div class="label">Full name</div><div class="box namebox"></div>
      <div class="label">Signature</div><div class="box sigbox"></div>
      <div class="label">Date</div><div class="box datebox"></div>
    </div>
    <div class="sigcol provider">
      <div class="sigtitle">Provider — Diallux AI</div>
      <div class="provname">Julio Cesar Martin del Campo Romo</div>
      <div class="provrole">Sole proprietor, operating as Diallux AI</div>
      <div class="provsigned">Signed by Provider</div>
      <div class="provdate">December 10, 2026</div>
    </div>
  </div>
  <div class="paybox">
    <div class="paytitle">One-time payment: CAD $997.00</div>
    <div class="paynote">Payment is collected through the secure payment link provided on completion of signing.</div>
  </div>
</div>
"""

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 0 }}
* {{ box-sizing: border-box }}
body {{ margin: 0; font-family: 'DejaVu Sans', Arial, sans-serif; color: #1a2333; font-size: 8.55pt; line-height: 1.36; }}
.page {{ width: 210mm; height: 297mm; padding: 16mm 20mm 12mm 20mm; position: relative; page-break-after: always; overflow: hidden; }}
.page:last-child {{ page-break-after: auto }}
.brand {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0a2540; padding-bottom: 4mm; }}
.logo {{ font-size: 15pt; font-weight: 700; color: #0a2540; letter-spacing: .5px; }}
.logo span {{ color: #7b73ff; }}
.meta {{ color: #5b6472; font-size: 8.2pt; }}
.sub {{ margin: 2mm 0 0 0 }}
h1 {{ font-size: 15.5pt; margin: 6mm 0 1mm 0; color: #0a2540; }}
.intro {{ margin: 4mm 0 1mm 0; color: #333c4c; }}
h3 {{ font-size: 9.6pt; margin: 4.2mm 0 1.4mm 0; color: #0a2540; }}
ul {{ margin: 0 0 0 0; padding-left: 4.2mm; }}
li {{ margin: 0 0 1.1mm 0; text-align: justify; }}
.footer {{ position: absolute; bottom: 7mm; left: 20mm; right: 20mm; display: flex; justify-content: space-between; font-size: 7.4pt; color: #8a93a3; border-top: 1px solid #e3e7ee; padding-top: 2mm; }}
.accept {{ position: absolute; left: 20mm; right: 20mm; top: 130mm; }}
.accept h3 {{ margin-top: 0 }}
.accept-note {{ font-size: 7.9pt; color: #5b6472; margin-bottom: 3mm; }}
.sigrow {{ display: flex; gap: 15mm; }}
.sigcol {{ width: 80mm; }}
.sigtitle {{ font-weight: 700; font-size: 8.6pt; color: #0a2540; border-bottom: 1px solid #c7ccd6; padding-bottom: 1.5mm; margin-bottom: 2.6mm; }}
.label {{ font-size: 7.2pt; color: #5b6472; text-transform: uppercase; letter-spacing: .5px; margin-bottom: .7mm; }}
.box {{ border: 1px solid #b9c0cc; border-radius: 2px; background: #fafbfd; }}
.namebox {{ height: 7.5mm; margin-bottom: 2.6mm; }}
.sigbox {{ height: 15mm; margin-bottom: 2.6mm; }}
.datebox {{ width: 45mm; height: 7.5mm; }}
.provider .provname {{ font-weight: 700; font-size: 8.6pt; margin-top: 1mm; }}
.provider .provrole {{ color: #5b6472; font-size: 8.1pt; margin-top: 1mm; }}
.provider .provsigned {{ margin-top: 9mm; font-style: italic; color: #333c4c; }}
.provider .provdate {{ margin-top: 2.5mm; color: #5b6472; }}
.paybox {{ margin-top: 6mm; border: 1px solid #7b73ff; border-radius: 3px; background: #f6f5ff; padding: 3.5mm 4mm; }}
.paytitle {{ font-weight: 700; font-size: 10.2pt; color: #0a2540; }}
.paynote {{ font-size: 8.1pt; color: #5b6472; margin-top: 1mm; }}
</style></head><body>
<div class="page">{page1}<div class="footer"><span>Diallux AI — Confidential</span><span>Page 1 of 3</span></div></div>
<div class="page">{page2}<div class="footer"><span>Diallux AI — Confidential</span><span>Page 2 of 3</span></div></div>
<div class="page">{page3}{acceptance}<div class="footer"><span>Diallux AI — Confidential</span><span>Page 3 of 3</span></div></div>
</body></html>"""

fields = [
    {"name": "Client Full Name", "type": "text", "role": "Client", "required": True, "areas": [frac(20, 153.5, 75, 7.5, 3)]},
    {"name": "Client Signature", "type": "signature", "role": "Client", "required": True, "preferences": {"format": "drawn_or_typed"}, "areas": [frac(20, 167, 75, 15, 3)]},
    {"name": "Client Date", "type": "date", "role": "Client", "required": True, "areas": [frac(20, 188, 45, 7.5, 3)]},
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    pg = b.new_page()
    pg.set_content(html, wait_until="load")
    pdf = os.path.join(FIX, "pioneer_sow.pdf")
    pg.pdf(path=pdf, format="A4", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    pg.set_viewport_size({"width": 794, "height": 2246})
    pg.screenshot(path=os.path.join(FIX, "pioneer_sow_preview.png"), full_page=True)
    b.close()
json.dump(fields, open(os.path.join(FIX, "pioneer_fields.json"), "w"), indent=2)
print("pdf:", os.path.getsize(pdf), "bytes; pages should be 2")
