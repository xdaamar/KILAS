import os
import argparse
from flask import Flask, render_template_string, request, jsonify, abort

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>FinTech Horizon &bull; Digital Banking & Settlement Gateway</title>
  <style>
    :root {
      --bg: #070d18; --surface: #0e1726; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --emerald: #10b981; --cyan: #06b6d4;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.2rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.2rem; font-weight: 800; color: #fff; display: flex; align-items: center; gap: 0.6rem; }
    .badge { background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.3); color: #34d399; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; }
    .hero { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; margin-bottom: 2rem; }
    .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5rem; margin-top: 1.5rem; }
    .card { background: #070e1b; border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; }
    .card-val { font-size: 1.5rem; font-weight: 700; color: var(--cyan); margin: 0.4rem 0; }
    .hint-alert { background: rgba(6,182,212,0.1); border: 1px solid rgba(6,182,212,0.3); border-radius: 6px; padding: 0.75rem 1rem; font-size: 0.82rem; margin-bottom: 1.5rem; color: #a5f3fc; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>🌐 Horizon Financial Gateway</span>
      <span class="badge">PROD-API-NODE-03</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">Core Banking Settlement v2.4.1</div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Target Bug Bounty Lab:</strong> Gateway memiliki rute tersembunyi dan file cadangan pengembang yang tidak tertaut di antarmuka navigasi. Gunakan <code>ffuf</code> atau <code>gobuster</code> dengan kamus <code>wordlists/endpoints.txt</code> untuk menemukan backup dan endpoint vault internal!
    </div>

    <div class="hero">
      <h1 style="font-size:1.75rem;font-weight:800;margin-bottom:0.5rem;">Digital Clearing & Liquidity Vault</h1>
      <p style="color:var(--muted);font-size:0.9rem;">
        Infrastruktur pemrosesan transaksi valas dan settlement antarbank real-time. Dokumentasi pengembang publik dibatasi.
      </p>

      <div class="grid">
        <div class="card">
          <div style="font-size:0.75rem;color:var(--muted);text-transform:uppercase;">Volume Harian (24H)</div>
          <div class="card-val">Rp 482,90 M</div>
          <div style="font-size:0.75rem;color:var(--emerald);">▲ +12.4% vs kemarin</div>
        </div>
        <div class="card">
          <div style="font-size:0.75rem;color:var(--muted);text-transform:uppercase;">Uptime Server</div>
          <div class="card-val">99.998%</div>
          <div style="font-size:0.75rem;color:var(--muted);">Latensi 1.2ms</div>
        </div>
        <div class="card">
          <div style="font-size:0.75rem;color:var(--muted);text-transform:uppercase;">Active Settlement Nodes</div>
          <div class="card-val">64 Nodes</div>
          <div style="font-size:0.75rem;color:var(--emerald);">Semua node sinkron</div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/backup.json")
def leaked_backup():
    """Leaked developer configuration found via ffuf fuzzing."""
    return jsonify({
        "environment": "production-fintech-node",
        "author": "devops-team@fintech-horizon.internal",
        "notes": "TODO: Migrasikan secret header sebelum rilis publik Q3",
        "endpoints": {
            "public_status": "/api/v1/status",
            "internal_reserve_vault": "/api/v2/internal/vault"
        },
        "internal_routing": {
            "required_header": "X-Internal-Secret",
            "access_token": "fintech-dev-access-2026"
        }
    })

@app.route("/config.bak")
def config_bak():
    return leaked_backup()

@app.route("/api/v1/status")
def api_status():
    return jsonify({"status": "healthy", "service": "Horizon Core Banking API", "version": "2.4.1"})

@app.route("/api/v2/internal")
def internal_index():
    return jsonify({"error": "Forbidden", "message": "Direct access to internal namespace is restricted."}), 403

@app.route("/api/v2/internal/vault")
def internal_vault():
    secret_header = request.headers.get("X-Internal-Secret")
    if secret_header == "fintech-dev-access-2026":
        return jsonify({
            "status": "authorized",
            "vault_ledger": "Horizon Bank Sovereign Reserve #001",
            "total_liquidity_usd": 1250000000.00,
            "security_token": "KILAS{ffuf_d1r3ct0ry_fuzz_g4t3w4y_7c3a91e5}",
            "authorized_by": "FinTech Security Architecture Team"
        })
    else:
        return jsonify({
            "status": "error",
            "message": "Akses Ditolak: Diperlukan header 'X-Internal-Secret: fintech-dev-access-2026' yang sah."
        }), 401

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8002)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
