import base64, json, os
from playwright.sync_api import sync_playwright
from common import artifacts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")
os.makedirs(FIX, exist_ok=True)

def mm(v, total):
    return round(v / total, 4)

W, H = 210.0, 297.0

def frac(x, y, w, h):
    return {"x": mm(x, W), "y": mm(y, H), "w": mm(w, W), "h": mm(h, H), "page": 1}

def html_doc(title, intro, clauses, parties, payment_note=""):
    (left_name, left_role), (right_name, right_role) = parties
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @page {{ size: A4; margin: 0 }}
    * {{ box-sizing: border-box }}
    body {{ margin: 0; width: 210mm; height: 297mm; font-family: 'DejaVu Sans', Arial, sans-serif; color: #1a2333; font-size: 9.4pt; line-height: 1.45; }}
    .page {{ padding: 18mm 20mm 15mm 20mm; height: 100%; position: relative; }}
    .brand {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0a2540; padding-bottom: 5mm; }}
    .logo {{ font-size: 16pt; font-weight: 700; color: #0a2540; letter-spacing: .5px; }}
    .logo span {{ color: #7b73ff; }}
    h1 {{ font-size: 17pt; margin: 8mm 0 2mm 0; color: #0a2540; }}
    .meta {{ color: #5b6472; font-size: 8.6pt; }}
    h2 {{ font-size: 10.5pt; margin: 5mm 0 1.5mm 0; color: #0a2540; }}
    p {{ margin: 0 0 2.5mm 0; text-align: justify; }}
    .sigwrap {{ position: absolute; left: 20mm; right: 20mm; top: 224mm; display: flex; gap: 15mm; }}
    .sigcol {{ width: 80mm; }}
    .sigtitle {{ font-weight: 700; font-size: 9.5pt; color: #0a2540; border-bottom: 1px solid #c7ccd6; padding-bottom: 1.5mm; margin-bottom: 3mm; }}
    .label {{ font-size: 7.6pt; color: #5b6472; text-transform: uppercase; letter-spacing: .5px; margin-bottom: .8mm; }}
    .box {{ border: 1px solid #b9c0cc; border-radius: 2px; background: #fafbfd; }}
    .namebox {{ height: 8mm; margin-bottom: 3mm; }}
    .sigbox {{ height: 16mm; margin-bottom: 3mm; }}
    .datebox {{ width: 45mm; height: 8mm; }}
    .note {{ margin-top: 4mm; font-size: 8.4pt; color: #5b6472; border-left: 3px solid #7b73ff; padding-left: 3mm; }}
    .footer {{ position: absolute; bottom: 8mm; left: 20mm; right: 20mm; display: flex; justify-content: space-between; font-size: 7.5pt; color: #8a93a3; border-top: 1px solid #e3e7ee; padding-top: 2mm; }}
    </style></head><body><div class="page">
      <div class="brand"><div class="logo">Diallux<span> AI</span></div><div class="meta">diallux-ai.com &middot; legal@diallux-ai.com</div></div>
      <h1>{title}</h1>
      <div class="meta">Effective date: December 10, 2026 &middot; Agreement ID: DLX-2026-1210</div>
      <p style="margin-top:5mm">{intro}</p>
      {''.join(f'<h2>{h}</h2><p>{b}</p>' for h, b in clauses)}
      {f'<div class="note">{payment_note}</div>' if payment_note else ''}
      <div class="sigwrap">
        <div class="sigcol"><div class="sigtitle">{left_name} — {left_role}</div>
          <div class="label">Full name</div><div class="box namebox"></div>
          <div class="label">Signature</div><div class="box sigbox"></div>
          <div class="label">Date</div><div class="box datebox"></div>
        </div>
        <div class="sigcol"><div class="sigtitle">{right_name} — {right_role}</div>
          <div class="label">Full name</div><div class="box namebox"></div>
          <div class="label">Signature</div><div class="box sigbox"></div>
          <div class="label">Date</div><div class="box datebox"></div>
        </div>
      </div>
      <div class="footer"><span>Diallux AI — Confidential</span><span>Page 1 of 1</span></div>
    </div></body></html>"""

doc1 = html_doc(
    "Master Services Agreement",
    "This Master Services Agreement (the \"Agreement\") is entered into by and between Diallux AI, a voice-automation agency (\"Provider\"), and Northwind HVAC Ltd (\"Client\"). The parties agree as follows:",
    [
        ("1. Services", "Provider will design, deploy, and operate AI voice agents and outbound calling campaigns for Client, as further described in each Statement of Work executed under this Agreement."),
        ("2. Fees", "Client will pay the fees stated in the applicable Statement of Work. Invoices are due within fourteen (14) days of receipt."),
        ("3. Term and termination", "This Agreement begins on the effective date and continues until terminated by either party with thirty (30) days' written notice."),
        ("4. Confidentiality", "Each party will protect the other party's confidential information and use it only to perform under this Agreement."),
    ],
    [("Northwind HVAC Ltd", "Client"), ("Diallux AI", "Provider")],
)
doc2 = html_doc(
    "Statement of Work — UK Voice Campaign",
    "This Statement of Work (\"SOW\") is issued under the Master Services Agreement between Diallux AI (\"Provider\") and Northwind HVAC Ltd (\"Client\") and covers the UK outbound voice campaign.",
    [
        ("1. Scope", "Provider will run a 30-day outbound calling campaign targeting 1,000 UK HVAC prospects, including AI qualification, appointment booking, and CRM hand-off."),
        ("2. Deliverables", "Campaign setup, script approval, live agents, weekly reporting, and a final performance summary."),
        ("3. Fees", "Campaign fee: GBP 1,450, invoiced on signature. Payment is collected through the secure payment link provided on completion."),
    ],
    [("Northwind HVAC Ltd", "Client"), ("Diallux AI", "Provider")],
    payment_note="A secure payment link will be shown after you complete signing.",
)

FIELDS = {
    "msa": [
        {"name": "Client Full Name", "type": "text", "role": "Client", "required": True, "areas": [frac(20, 237, 70, 8)]},
        {"name": "Client Signature", "type": "signature", "role": "Client", "required": True, "preferences": {"format": "drawn"}, "areas": [frac(20, 248, 70, 16)]},
        {"name": "Client Date", "type": "date", "role": "Client", "required": True, "areas": [frac(20, 267, 45, 8)]},
        {"name": "Provider Full Name", "type": "text", "role": "Provider", "required": True, "areas": [frac(115, 237, 70, 8)]},
        {"name": "Provider Signature", "type": "signature", "role": "Provider", "required": True, "preferences": {"format": "upload"}, "areas": [frac(115, 248, 70, 16)]},
        {"name": "Provider Date", "type": "date", "role": "Provider", "required": True, "areas": [frac(115, 267, 45, 8)]},
    ],
    "sow": [
        {"name": "Client Full Name", "type": "text", "role": "Client", "required": True, "areas": [frac(20, 237, 70, 8)]},
        {"name": "Client Signature", "type": "signature", "role": "Client", "required": True, "preferences": {"format": "drawn"}, "areas": [frac(20, 248, 70, 16)]},
        {"name": "Client Date", "type": "date", "role": "Client", "required": True, "areas": [frac(20, 267, 45, 8)]},
    ],
}

def make_sig_png(page, path, seed=0):
    data = page.evaluate("""(seed) => {
      const c = document.createElement('canvas'); c.width = 900; c.height = 260;
      const x = c.getContext('2d'); x.clearRect(0,0,900,260);
      x.strokeStyle = '#0a2540'; x.lineCap = 'round'; x.lineJoin = 'round';
      x.lineWidth = 6;
      const pts = seed === 0 ? [
        [70,190],[120,120],[160,90],[185,120],[175,175],[150,190],[210,150],[280,110],[330,130],
        [300,180],[290,200],[350,160],[420,120],[460,140],[430,185],[420,200],[490,150],[560,120],
        [610,145],[590,185],[620,175],[700,140],[760,150],[820,135],[860,155]
      ] : [
        [60,170],[110,150],[160,190],[200,110],[240,90],[260,140],[300,190],[360,120],[420,100],
        [470,145],[500,195],[560,150],[620,110],[660,130],[700,180],[760,140],[820,120],[870,150]
      ];
      x.beginPath(); x.moveTo(pts[0][0], pts[0][1]);
      for (let i=1;i<pts.length-1;i++) {
        const xc=(pts[i][0]+pts[i+1][0])/2, yc=(pts[i][1]+pts[i+1][1])/2;
        x.quadraticCurveTo(pts[i][0], pts[i][1], xc, yc);
      }
      x.stroke();
      x.beginPath(); x.moveTo(70,225); x.quadraticCurveTo(400,215,850,225); x.lineWidth=2; x.stroke();
      return c.toDataURL('image/png');
    }""", seed)
    with open(path, "wb") as f:
        f.write(base64.b64decode(data.split(",", 1)[1]))

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    pg = b.new_page()
    for key, title, htm in [("msa", "Master Services Agreement", doc1), ("sow", "Statement of Work", doc2)]:
        pg.set_content(htm, wait_until="load")
        pg.pdf(path=os.path.join(FIX, key + ".pdf"), format="A4", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        pg.screenshot(path=os.path.join(FIX, key + "_preview.png"), full_page=True)
        print("pdf:", key, os.path.getsize(os.path.join(FIX, key + ".pdf")), "bytes")
    make_sig_png(pg, os.path.join(FIX, "sig_client.png"), 0)
    make_sig_png(pg, os.path.join(FIX, "sig_provider.png"), 1)
    print("signature PNGs written")
    b.close()

json.dump(FIELDS, open(os.path.join(FIX, "fields.json"), "w"), indent=2)
print("fields.json written")
