import os
import argparse
from flask import Flask, render_template_string, request, jsonify, Response

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>AeroLogix &bull; International Freight & Cargo Logistics Tracker</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0f192b; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --indigo: #6366f1;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.2rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: linear-gradient(135deg, var(--cyan), var(--indigo)); color: #fff; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; }
    .hero { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; margin-bottom: 2rem; }
    .hint-alert { background: rgba(6,182,212,0.1); border: 1px solid rgba(6,182,212,0.3); border-radius: 6px; padding: 0.75rem 1rem; font-size: 0.82rem; margin-bottom: 1.5rem; color: #a5f3fc; }
    .search-box { display: flex; gap: 0.75rem; margin-top: 1rem; }
    input { flex: 1; background: #070c14; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; font-size: 0.9rem; }
    button { background: var(--cyan); color: #000; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; font-weight: 700; cursor: pointer; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>✈️ AeroLogix Global Freight</span>
      <span class="badge">CARGO-OPS v4.2</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">Global Air Waybill & Manifest System</div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing:</strong> Gunakan <code>nmap -p 8005 -sV --script http-enum,http-headers,http-methods {{ target_host }}</code> untuk melakukan enumerasi servis web, header banner, dan path API internal yang tersembunyi.
    </div>

    <div class="hero">
      <h1 style="font-size:1.6rem;font-weight:800;margin-bottom:0.5rem;">Pelacakan Kargo Udara Internasional</h1>
      <p style="color:var(--muted);font-size:0.9rem;">Masukkan nomor Air Waybill (AWB) kargo penerbangan komersial:</p>

      <div class="search-box">
        <input type="text" placeholder="misal: AWB-8829-CGK" value="AWB-8829-CGK">
        <button type="button" onclick="alert('Status: Kargo transit di Changi Airport (SIN) - Estimasi tiba 2 jam.')">Lacak Kargo</button>
      </div>
    </div>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    resp = Response(render_template_string(HTML_TEMPLATE, target_host=request.host.rsplit(":", 1)[0]))
    resp.headers["Server"] = "AeroLogix-Dispatch/4.2.0"
    resp.headers["X-Operational-Docs"] = "/api-docs"
    resp.headers["X-Service-Mesh"] = "internal-ops-cluster-alpha"
    return resp

@app.route("/api-docs")
def api_docs():
    """Hidden API documentation found via Nmap banner/enum script."""
    return jsonify({
        "swagger": "2.0",
        "info": {
            "title": "AeroLogix Cargo Operations Internal API",
            "version": "4.2.0",
            "description": "Internal routing and restricted cargo manifest extraction service."
        },
        "paths": {
            "/ops/cargo-manifest": {
                "get": {
                    "summary": "Membaca manifest muatan kargo prioritas tinggi / militer.",
                    "parameters": [
                        {
                            "name": "X-Cargo-Privilege",
                            "in": "header",
                            "required": True,
                            "type": "string",
                            "description": "Header otorisasi operasional. Nilai yang sah: 'operational-superadmin'"
                        }
                    ]
                }
            }
        }
    })

@app.route("/ops/cargo-manifest")
def cargo_manifest():
    privilege = request.headers.get("X-Cargo-Privilege")
    if privilege == "operational-superadmin":
        return jsonify({
            "status": "authorized",
            "manifest_id": "CARGO-SEC-MIL-9011",
            "destination": "Halim Perdanakusuma AFB",
            "cargo_type": "Classified Defense Avionics & Telemetry Hardware",
            "authorization_flag": "KILAS{nm4p_s3rv1c3_3num_m4n1f3st_6b82f0}",
            "verified_by": "AeroLogix Senior Operations Controller"
        })
    else:
        return jsonify({
            "status": "error",
            "code": 403,
            "message": "Akses Ditolak: Diperlukan header 'X-Cargo-Privilege: operational-superadmin' untuk mengakses manifest operasi."
        }), 403

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8005)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
