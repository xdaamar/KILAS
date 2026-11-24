import os
import argparse
import urllib.request
import urllib.parse
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>PDF Forge &bull; Cloud Webhook Previewer & Invoice Generator</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0e1728; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --indigo: #6366f1;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.25rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: rgba(99,102,241,0.15); color: #a5b4fc; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1000px; margin: 2rem auto; padding: 0 1.5rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; margin-bottom: 1.5rem; }
    .hint-alert { background: rgba(6,182,212,0.1); border: 1px solid rgba(6,182,212,0.3); border-radius: 6px; padding: 0.85rem 1rem; font-size: 0.85rem; margin-bottom: 1.5rem; color: #a5f3fc; }
    .input-group { display: flex; gap: 0.75rem; margin-top: 1rem; }
    input { flex: 1; background: #060a12; border: 1px solid var(--border); border-radius: 6px; padding: 0.8rem 1rem; color: #fff; font-size: 0.9rem; }
    button { background: var(--indigo); color: #fff; border: none; padding: 0.8rem 1.5rem; border-radius: 6px; font-weight: 600; cursor: pointer; }
    button:hover { background: #4f46e5; }
    .preview-box { background: #05080f; border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; margin-top: 1.5rem; font-family: monospace; font-size: 0.85rem; color: #cbd5e1; max-height: 400px; overflow-y: auto; white-space: pre-wrap; display: none; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>📄 PDF Forge Webhook Service</span>
      <span class="badge">CLOUD-RENDERER v3.1</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">Automated URL Capture & Metadata Parser</div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing (SSRF):</strong> Layanan ini memproses dan mengambil konten dari URL yang dikirimkan klien. Terdapat proteksi blacklist sederhana yang memblokir kata <code>localhost</code>, namun gagal memeriksa representasi alamat IP (seperti <code>127.0.0.1</code> atau <code>0.0.0.0</code>). Ambil kredensial rahasia dari endpoint internal <code>http://127.0.0.1:8008/internal/metadata/keys</code>!
    </div>

    <div class="card">
      <h2 style="font-size:1.35rem;margin-bottom:0.4rem;">Pratinjau Halaman Web & Pengambilan Konten</h2>
      <p style="color:var(--muted);font-size:0.9rem;">Masukkan URL publik dokumen HTML untuk di-render oleh worker backend:</p>

      <div class="input-group">
        <input type="text" id="target-url" placeholder="https://example.com/invoice.html" value="http://127.0.0.1:8008/internal/metadata/keys">
        <button type="button" onclick="fetchPreview()">Ambil Metadata URL &rarr;</button>
      </div>

      <div id="preview-output" class="preview-box"></div>
    </div>
  </div>

  <script>
    async function fetchPreview() {
      const urlInput = document.getElementById('target-url').value.trim();
      const out = document.getElementById('preview-output');
      out.style.display = 'block';
      out.innerText = 'Mengirim request dari server backend...';

      try {
        const res = await fetch('/api/fetch-preview', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({url: urlInput})
        });
        const data = await res.json();
        out.innerText = JSON.stringify(data, null, 2);
      } catch (err) {
        out.innerText = 'Error: ' + err.message;
      }
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/internal/metadata/keys")
def internal_keys():
    """Restricted internal endpoint intended for server-side access only."""
    return jsonify({
        "cloud_provider": "Sovereign-Cloud-IAAS",
        "instance_id": "i-088f192b47ac2",
        "security_credentials": {
            "AccessKeyId": "AKIA-INTERNAL-MASTER-ROOT",
            "SecretAccessKey": "KILAS{ssrf_1nt3rn4l_m3t4d4t4_byp4ss_55a1e7}",
            "Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.internal.session"
        },
        "description": "Sensitive IAM Master Metadata Credentials"
    })

@app.route("/api/fetch-preview", methods=["POST"])
def fetch_preview():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()

    if not url:
        return jsonify({"status": "error", "message": "Parameter URL wajib diisi"}), 400

    parsed = urllib.parse.urlparse(url)
    hostname = parsed.hostname or ""

    # Naive blacklist SSRF filter: only checks literal string "localhost"
    if "localhost" in hostname.lower():
        return jsonify({
            "status": "error",
            "message": "Blocked Host: Akses ke 'localhost' dilarang oleh kebijakan keamanan sistem!"
        }), 403

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "PDF-Forge-Renderer-Worker/3.1 (SSRF-Audit)"}
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            content = response.read(4096).decode("utf-8", errors="ignore")
            return jsonify({
                "status": "success",
                "resolved_url": url,
                "content_preview": content
            })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Gagal mengambil URL: {str(e)}"}), 500

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8008)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
