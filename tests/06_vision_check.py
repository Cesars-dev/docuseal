import base64, json, os, urllib.error, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = None
for line in open("/home/julio/projects/.env"):
    line = line.strip()
    if line.startswith("OPENAI_API_KEY="):
        KEY = line.split("=", 1)[1].strip()
        break
assert KEY, "OPENAI_API_KEY missing"

def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()

signed = os.path.join(ROOT, "tests", "artifacts", "signed")
imgs = [("MSA", os.path.join(signed, "sub1_page-1.png")), ("SOW", os.path.join(signed, "sub2_page-1.png"))]
content = [{"type": "text", "text": (
    "You are auditing two digitally signed business documents. Image 1 is a Master Services Agreement (MSA) "
    "with Client and Provider signature blocks. Image 2 is a Statement of Work (SOW) with one Client block. "
    "Return strict JSON: {\"documents\": [ {doc, client_name, client_name_present, client_signature_present, "
    "client_date, provider_name, provider_name_present, provider_signature_present, provider_date, anomalies} ]}. "
    "client_signature_present/provider_signature_present must be true only when a handwritten stroke image is visible "
    "in that signature box. Use null for blocks that do not exist in the document."
)}]
for label, path in imgs:
    content.append({"type": "text", "text": f"Image {label}:"})
    content.append({"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64(path), "detail": "high"}})

last = None
for model in ["gpt-4o-mini", "gpt-4.1-mini"]:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }).encode()
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=body,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            resp = json.loads(r.read().decode())
        text = resp["choices"][0]["message"]["content"]
        print("model:", model)
        print(text)
        out = os.path.join(ROOT, "tests", "artifacts", "vision_report.json")
        open(out, "w").write(text)
        print("saved:", out)
        break
    except urllib.error.HTTPError as e:
        last = e
        print("model failed:", model, e.code, e.read().decode()[:200])
else:
    raise last
