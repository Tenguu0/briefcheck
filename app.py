#!/usr/bin/env python3
"""BriefCheck web UI — stdlib only. Jalankan: python3 app.py  -> http://127.0.0.1:8765"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from briefcheck import analyze

EXAMPLE = """Fireworks Ultra-fast Buildathon — Online, Dec 14-20 2026.
Solo builders and teams of up to five. Register individually with your Nexus email, 18+.
Build a new project with Fireworks Nexus. AI coding assistants allowed, disclose use.
Submit by Dec 21, 2026 07:59 UTC on HackerSquad: project overview, public GitHub repo,
demo video, builder/track info, private redacted Nexus dashboard screenshot.
Up to $100K in prizes. Register and claim your Nexus Pro pass or credits."""

PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BriefCheck — gate check brief hackathon</title>
<style>
:root{--sage:#e9eee4;--ink:#1c2b21;--stamp:#c73e1d;--ok:#1e7a46;--warn:#b07d10;--line:#b9c4ae}
*{box-sizing:border-box}body{margin:0;background:var(--sage);color:var(--ink);
font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.5}
main{max-width:980px;margin:0 auto;padding:28px 18px 60px}
h1{font-family:Georgia,"Times New Roman",serif;font-size:clamp(34px,7vw,56px);line-height:1.05;margin:8px 0}
.lede{max-width:62ch;font-size:17px}
.ticket{background:#fbfcf7;border:2px solid var(--ink);border-radius:6px;display:grid;
grid-template-columns:1.15fr .85fr;overflow:hidden;margin-top:22px}
.stub{padding:20px}.stub+.stub{border-left:2px dashed var(--line)}
@media(max-width:720px){.ticket{grid-template-columns:1fr}.stub+.stub{border-left:0;border-top:2px dashed var(--line)}}
textarea{width:100%;min-height:260px;padding:12px;border:1.5px solid var(--ink);border-radius:4px;
font:14px/1.5 ui-monospace,Menlo,monospace;background:#fff;color:var(--ink)}
button{background:var(--ink);color:#fbfcf7;border:0;border-radius:4px;padding:12px 20px;
font-size:16px;font-weight:650;cursor:pointer;margin:12px 8px 0 0}
button.ghost{background:transparent;color:var(--ink);border:1.5px solid var(--ink)}
button:focus-visible,textarea:focus-visible{outline:3px solid var(--stamp);outline-offset:2px}
.stamp{display:inline-block;border:3px solid var(--stamp);color:var(--stamp);border-radius:4px;
padding:6px 14px;font-weight:800;letter-spacing:.04em;transform:rotate(-3deg);font-size:20px}
.score{font-family:Georgia,serif;font-size:64px;line-height:1;margin:14px 0 2px}
.gate{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)}
.dot{flex:0 0 14px;height:14px;border-radius:50%;margin-top:5px;border:2px solid var(--ink)}
.pass{background:var(--ok)}.fail{background:var(--stamp)}.warn{background:var(--warn)}.unknown{background:#fff}
small{color:#46543f}pre{white-space:pre-wrap;background:#fff;border:1px solid var(--line);
border-radius:4px;padding:12px;font-size:13px}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head><body><main>
<p>Untuk builder phone-only yang waktunya bentrok di mana-mana</p>
<h1>Tempel briefnya.<br>Lihat gate-nya sebelum gas.</h1>
<p class="lede">BriefCheck membaca teks brief hackathon dan menandai delapan gate yang
paling sering membuang waktu: entry fee, online/offline, solo/tim, negara, aturan AI,
cash vs kredit, syarat submit, dan deadline. Deterministik, tanpa akun, tanpa API key.</p>
<div class="ticket">
<section class="stub"><label for="brief"><strong>Teks brief</strong></label>
<textarea id="brief" placeholder="Tempel brief hackathon di sini…"></textarea>
<button id="go">Cek gate brief ini</button>
<button class="ghost" id="ex">Pakai contoh Fireworks</button>
<p><small>Contoh bawaan diringkas dari halaman resmi Fireworks Ultra-fast Buildathon.</small></p>
</section>
<section class="stub" aria-live="polite"><div id="out">
<p>Hasil cek muncul di sini sebagai kartu gate yang bisa disalin.</p></div>
<button class="ghost" id="copy" hidden>Salin hasil</button></section>
</div></main>
<script>
const EXAMPLE=__EXAMPLE__;let last="";
async function check(){const t=document.getElementById('brief').value;
const r=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({text:t})});const d=await r.json();last=d.copy_text;
document.getElementById('copy').hidden=false;
document.getElementById('out').innerHTML=
`<span class="stamp">${d.verdict}</span><div class="score">${d.score}<small>/100</small></div>
<p>Deadline terdeteksi: <strong>${d.deadline}</strong></p>`+
Object.values(d.gates).map(g=>`<div class="gate"><span class="dot ${g.status}"></span>
<div><strong>${g.label}</strong> — ${g.status}<br><small>${g.detail}</small></div></div>`).join('')+
(d.questions.length?`<h3>Belum terjawab</h3><ul>${d.questions.map(q=>`<li>${q}</li>`).join('')}</ul>`:'')+
`<h3>Rencana build 7 hari</h3><ol>${d.plan_7d.map(p=>`<li>${p}</li>`).join('')}</ol>`;}
document.getElementById('go').onclick=check;
document.getElementById('ex').onclick=()=>{document.getElementById('brief').value=EXAMPLE;check();};
document.getElementById('copy').onclick=()=>navigator.clipboard.writeText(last);
</script></body></html>""".replace("__EXAMPLE__", json.dumps(EXAMPLE))

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = PAGE.encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        if self.path != "/api/analyze":
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        body = json.dumps(analyze(data.get("text", ""))).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("BriefCheck: http://127.0.0.1:8765")
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
