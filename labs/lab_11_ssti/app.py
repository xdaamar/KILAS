import os
import argparse
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>MailCraft &bull; Marketing Campaign & Email Automation SaaS</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0f192b; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --indigo: #6366f1; --cyan: #06b6d4; --emerald: #10b981;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.25rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: linear-gradient(135deg, var(--indigo), var(--cyan)); color: #fff; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; }
    .layout { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.85rem 1rem; font-size: 0.85rem; margin-bottom: 1.5rem; color: #c7d2fe; }
    textarea { width: 100%; height: 180px; background: #070c14; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; font-family: monospace; font-size: 0.88rem; margin-bottom: 1rem; resize: vertical; }
    button { background: var(--indigo); color: #fff; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; font-weight: 600; cursor: pointer; }
    button:hover { background: #4f46e5; }
    .preview-box { background: #060a12; border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; min-height: 180px; font-size: 0.9rem; line-height: 1.6; color: #cbd5e1; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>✉️ MailCraft Marketing Automation</span>
      <span class="badge">CAMPAIGN-BUILDER v3.4</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">Dynamic Newsletter Template Studio</div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing (Server-Side Template Injection - SSTI):</strong> Fitur preview template email merender input template klien secara langsung menggunakan Jinja2 template engine. Identifikasi celah SSTI menggunakan ekspresi <code>{{ 7*7 }}</code>, lalu jelajahi struktur kelas Python MRO untuk mengekstrak file <code>flag.txt</code>!
    </div>

    <div class="layout">
      <!-- Editor Column -->
      <div class="card">
        <h2 style="font-size:1.15rem;margin-bottom:0.75rem;">Email Template Designer</h2>
        <p style="color:var(--muted);font-size:0.82rem;margin-bottom:1rem;">Tulis kode template email dengan variabel dinamis:</p>
        
        <textarea id="tpl-input">Halo Pelanggan Setia!
Terima kasih telah bergabung di promo Q4 kami.
ID Kupon Promo Anda: {{ 7*7 }}</textarea>
        
        <button type="button" onclick="renderPreview()">Render Preview Template &rarr;</button>
      </div>

      <!-- Live Preview Column -->
      <div class="card">
        <h2 style="font-size:1.15rem;margin-bottom:0.75rem;color:var(--cyan);">Hasil Render Email Client</h2>
        <p style="color:var(--muted);font-size:0.82rem;margin-bottom:1rem;">Pratinjau visual yang akan diterima oleh penerima email:</p>
        
        <div id="preview-container" class="preview-box">
          Tekan 'Render Preview Template' untuk melihat hasil kompilasi Jinja2...
        </div>
      </div>
    </div>
  </div>

  <script>
    async function renderPreview() {
      const content = document.getElementById('tpl-input').value;
      const box = document.getElementById('preview-container');
      box.innerText = 'Merender template di server backend...';

      try {
        const res = await fetch('/api/template/preview', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({template_content: content})
        });
        const data = await res.json();
        if (data.status === 'success') {
          box.innerHTML = data.rendered_html;
        } else {
          box.innerText = 'Error: ' + data.message;
        }
      } catch (err) {
        box.innerText = 'Error: ' + err.message;
      }
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/template/preview", methods=["POST"])
def preview_template():
    data = request.get_json(silent=True) or {}
    template_content = data.get("template_content", "")

    if not template_content:
        return jsonify({"status": "error", "message": "Konten template kosong"}), 400

    try:
        # Vulnerable to SSTI: Directly renders untrusted user string through Jinja2
        rendered = render_template_string(template_content)
        return jsonify({"status": "success", "rendered_html": rendered})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8011)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
