import os
import argparse
from flask import Flask, render_template_string, request, jsonify, send_file, Response

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Medix Health &bull; Electronic Health Record (EHR) Portal</title>
  <style>
    :root {
      --bg: #090e17; --surface: #0f1929; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --emerald: #10b981;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.2rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: rgba(6,182,212,0.15); border: 1px solid rgba(6,182,212,0.3); color: #67e8f9; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; }
    .alert { background: rgba(6,182,212,0.1); border: 1px solid rgba(6,182,212,0.3); border-radius: 8px; padding: 1rem; margin-bottom: 2rem; font-size: 0.85rem; color: #a5f3fc; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 1.5rem; margin-bottom: 1.5rem; }
    .report-table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    .report-table th, .report-table td { padding: 0.75rem; text-align: left; border-bottom: 1px solid var(--border); font-size: 0.85rem; }
    .report-table th { color: var(--muted); text-transform: uppercase; font-size: 0.75rem; }
    a.btn-dl { background: rgba(255,255,255,0.06); border: 1px solid var(--border); color: #fff; padding: 0.3rem 0.7rem; border-radius: 4px; text-decoration: none; font-size: 0.8rem; }
    a.btn-dl:hover { background: rgba(255,255,255,0.12); }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>🏥 Medix Clinical EHR</span>
      <span class="badge">CLINICAL AUDIT v1.9</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">Sistem Arsip & Rekam Medis Rumah Sakit</div>
  </header>

  <div class="container">
    <div class="alert">
      <strong>🎯 Pentest Briefing:</strong> Gunakan <code>nikto -h http://{{ target_host }}:8004</code> untuk memindai miskonfigurasi server, direktori upload, dan endpoint diagnostik. Cari informasi rahasia pada file audit medis melalui Path Traversal!
    </div>

    <div class="card">
      <h2 style="font-size:1.2rem;margin-bottom:0.5rem;">Arsip Laporan Laboratorium Klinis</h2>
      <p style="color:var(--muted);font-size:0.85rem;">Daftar file hasil pemeriksaan laboratorium berkala:</p>

      <table class="report-table">
        <thead>
          <tr>
            <th>Nomor Sampel</th>
            <th>Departemen</th>
            <th>Tanggal Arsip</th>
            <th>Aksi Unduh</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>LAB-2026-0819</td>
            <td>Hematologi & Imunologi</td>
            <td>24 Nov 2026</td>
            <td><a href="/api/download?file=sample_lab_01.txt" class="btn-dl">Unduh Laporan &rarr;</a></td>
          </tr>
          <tr>
            <td>LAB-2026-0820</td>
            <td>Patologi Anatomi</td>
            <td>23 Nov 2026</td>
            <td><a href="/api/download?file=sample_lab_02.txt" class="btn-dl">Unduh Laporan &rarr;</a></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</body>
</html>
"""

# Ensure sample files exist
PUBLIC_DIR = os.path.join(BASE_DIR, "public_reports")
PRIVATE_DIR = os.path.join(BASE_DIR, "private_vault")
os.makedirs(PUBLIC_DIR, exist_ok=True)
os.makedirs(PRIVATE_DIR, exist_ok=True)

with open(os.path.join(PUBLIC_DIR, "sample_lab_01.txt"), "w") as f:
    f.write("Laporan Medis Pasien #8819\nHematologi Rutin: Normal\nLeukosit: 7.200 /uL\nDokter Pemeriksa: dr. Hendra Sp.PK\n")

with open(os.path.join(PUBLIC_DIR, "sample_lab_02.txt"), "w") as f:
    f.write("Laporan Medis Pasien #8820\nUji Toksikologi: Negatif\nStatus: Rawat Jalan\n")

with open(os.path.join(PRIVATE_DIR, "confidential_audit.txt"), "w") as f:
    f.write("MEDIX HOSPITAL INTERNAL AUDIT LOG 2026\n=======================================\nConfidential Key: KILAS{n1kt0_m1sc0nf1g_p4th_tr4v3rs41_99c4d1}\nAuthorized by: Medical Ethics & Cyber Board\n")

@app.route("/")
def index():
    # Intentionally missing standard security headers (X-Frame-Options, CSP, HSTS) for Nikto detection
    resp = Response(render_template_string(HTML_TEMPLATE, target_host=request.host.rsplit(":", 1)[0]))
    resp.headers["Server"] = "Medix-EHR-Internal-Server/1.2"
    return resp

@app.route("/debug/env")
def debug_env():
    """Misconfigured exposed debug endpoint flagged by Nikto."""
    return jsonify({
        "app_env": "production-clinical-ehr",
        "debug": True,
        "base_directory": BASE_DIR,
        "private_audit_file": "private_vault/confidential_audit.txt",
        "supported_formats": ["txt", "pdf", "csv"]
    })

@app.route("/debug/server-status")
def server_status():
    return jsonify({"uptime": "14 days, 3 hours", "active_db_connections": 12, "status": "nominal"})

@app.route("/api/download")
def download_file():
    filename = request.args.get("file", "")
    if not filename:
        return "Parameter 'file' tidak diberikan", 400

    # Vulnerable to Directory Traversal (e.g. ../private_vault/confidential_audit.txt)
    target_path = os.path.join(PUBLIC_DIR, filename)

    try:
        if os.path.exists(target_path):
            with open(target_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            return Response(content, mimetype="text/plain")
        else:
            return f"File tidak ditemukan di path: {target_path}", 404
    except Exception as e:
        return str(e), 500

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8004)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
