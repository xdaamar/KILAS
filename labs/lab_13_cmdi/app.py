import os
import subprocess
import argparse
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>NetGuard &bull; Enterprise NOC Diagnostics Console</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0f192b; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --emerald: #10b981; --rose: #f43f5e;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.25rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: rgba(16,185,129,0.15); color: #34d399; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1000px; margin: 2rem auto; padding: 0 1.5rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; margin-bottom: 1.5rem; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.85rem 1rem; font-size: 0.85rem; margin-bottom: 1.5rem; color: #c7d2fe; }
    .input-group { display: flex; gap: 0.75rem; margin-top: 1rem; }
    input { flex: 1; background: #070c14; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; font-size: 0.9rem; font-family: monospace; }
    button { background: var(--cyan); color: #000; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; font-weight: 700; cursor: pointer; }
    .terminal-out { background: #05080f; border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; margin-top: 1.5rem; font-family: monospace; font-size: 0.85rem; color: #34d399; white-space: pre-wrap; min-height: 140px; display: none; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>🌐 NetGuard Operations Console</span>
      <span class="badge">NOC-MONITOR-v5.0</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">Automated Connectivity & Ping Utility</div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing (OS Command Injection):</strong> Fitur diagnostik jaringan mengeksekusi perintah shell <code>ping</code> secara langsung. Sistem memblokir karakter spasi <code>' '</code>. Terapkan teknik bypass spasi Linux menggunakan variabel environment <code>${IFS}</code> untuk membaca <code>flag_vault.txt</code>!
    </div>

    <div class="card">
      <h2 style="font-size:1.25rem;margin-bottom:0.4rem;">ICMP Latency & Node Reachability Check</h2>
      <p style="color:var(--muted);font-size:0.85rem;">Masukkan IP atau Hostname server tujuan untuk diuji:</p>

      <div class="input-group">
        <input type="text" id="host-input" value="127.0.0.1" placeholder="misal: 127.0.0.1">
        <button type="button" onclick="runPing()">Kirim ICMP Ping &rarr;</button>
      </div>

      <div id="output-box" class="terminal-out"></div>
    </div>
  </div>

  <script>
    async function runPing() {
      const host = document.getElementById('host-input').value.trim();
      const out = document.getElementById('output-box');
      out.style.display = 'block';
      out.innerText = 'Mengirim request ping ke server...';

      try {
        const res = await fetch('/api/diagnostics/ping', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({host: host})
        });
        const data = await res.json();
        out.innerText = data.output || data.message;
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

@app.route("/api/diagnostics/ping", methods=["POST"])
def ping_diagnostic():
    data = request.get_json(silent=True) or {}
    host = data.get("host", "").strip()

    if not host:
        return jsonify({"status": "error", "message": "Host tidak boleh kosong"}), 400

    # Naive filter: blocks literal whitespace character
    if " " in host:
        return jsonify({
            "status": "error",
            "message": "Blocked: Karakter spasi dilarang dalam parameter host demi keamanan."
        }), 400

    # -c (Unix) vs -n (Windows) keeps the legit ping working per host OS; the injection flaw is unchanged
    cmd = f"ping {'-n' if os.name == 'nt' else '-c'} 1 {host}"
    try:
        # Command Injection Vulnerability (shell=True)
        out = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=4, cwd=BASE_DIR)
        return jsonify({"status": "success", "output": out.decode('utf-8', errors='ignore')})
    except subprocess.CalledProcessError as e:
        return jsonify({"status": "error", "output": e.output.decode('utf-8', errors='ignore')})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8013)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
