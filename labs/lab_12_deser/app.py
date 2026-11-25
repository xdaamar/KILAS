import os
import base64
import pickle
import argparse
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>DataMesh &bull; IoT Telemetry & Analytics Gateway</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0f192b; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --emerald: #10b981; --amber: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.25rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: rgba(6,182,212,0.15); color: #67e8f9; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; }
    .layout { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; }
    .hint-alert { background: rgba(6,182,212,0.1); border: 1px solid rgba(6,182,212,0.3); border-radius: 6px; padding: 0.85rem 1rem; font-size: 0.85rem; margin-bottom: 1.5rem; color: #a5f3fc; }
    textarea { width: 100%; height: 140px; background: #070c14; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; font-family: monospace; font-size: 0.85rem; margin-bottom: 1rem; }
    button { background: var(--cyan); color: #000; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; font-weight: 700; cursor: pointer; }
    .metric-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem; }
    .metric-card { background: #070b14; border: 1px solid var(--border); border-radius: 8px; padding: 1rem; }
    .val { font-size: 1.35rem; font-weight: 700; color: var(--emerald); margin-top: 0.2rem; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>📡 DataMesh Telemetry Gateway</span>
      <span class="badge">IOT-CLUSTER-v2.1</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">Sensor Ingestion & Serialization Pipeline</div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing (Insecure Deserialization):</strong> Layanan ini mendukung impor profil analitik sensor IoT menggunakan Base64 Python <code>pickle</code>. Buat payload serialisasi dengan class Python yang memiliki method <code>__reduce__</code> untuk membaca file <code>telemetry_vault.txt</code> di server!
    </div>

    <div class="layout">
      <!-- Left: Telemetry Dashboard -->
      <div class="card">
        <h2 style="font-size:1.15rem;margin-bottom:0.5rem;">Live Node Sensors Status</h2>
        <p style="color:var(--muted);font-size:0.82rem;">Ringkasan metrik dari 45 cluster sensor aktif:</p>

        <div class="metric-grid">
          <div class="metric-card">
            <span style="font-size:0.75rem;color:var(--muted);">Suhu Inti Sensor</span>
            <div class="val">42.8 °C</div>
          </div>
          <div class="metric-card">
            <span style="font-size:0.75rem;color:var(--muted);">Throughput Stream</span>
            <div class="val">1.84 Gbps</div>
          </div>
          <div class="metric-card">
            <span style="font-size:0.75rem;color:var(--muted);">Packet Loss</span>
            <div class="val">0.001%</div>
          </div>
          <div class="metric-card">
            <span style="font-size:0.75rem;color:var(--muted);">Active Nodes</span>
            <div class="val">45 / 45</div>
          </div>
        </div>

        <div style="margin-top:1.5rem;padding:0.85rem;background:#060a12;border-radius:6px;border:1px solid var(--border);font-size:0.82rem;">
          <span style="color:var(--muted);display:block;margin-bottom:0.3rem;">Export Profil Standar Saat Ini (Base64):</span>
          <code id="default-export-code" style="word-break:break-all;color:var(--cyan);">{{ default_b64 }}</code>
        </div>
      </div>

      <!-- Right: Import Profile -->
      <div class="card">
        <h2 style="font-size:1.15rem;margin-bottom:0.5rem;">Import Sensor Telemetry Profile</h2>
        <p style="color:var(--muted);font-size:0.82rem;margin-bottom:1rem;">Muat profil konfigurasi analitik serial (Base64 Pickle):</p>

        <textarea id="profile-input" placeholder="Masukkan base64 serialized payload...">{{ default_b64 }}</textarea>
        <button type="button" onclick="importProfile()">Muat Profil Telemetri &rarr;</button>

        <div id="import-result" style="margin-top:1.25rem;padding:1rem;background:#060a12;border-radius:6px;border:1px solid var(--border);font-family:monospace;font-size:0.85rem;display:none;"></div>
      </div>
    </div>
  </div>

  <script>
    async function importProfile() {
      const dataStr = document.getElementById('profile-input').value.trim();
      const resBox = document.getElementById('import-result');
      resBox.style.display = 'block';
      resBox.innerText = 'Melakukan deserialisasi di server...';

      try {
        const res = await fetch('/api/telemetry/import-profile', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({profile_data: dataStr})
        });
        const data = await res.json();
        resBox.innerText = JSON.stringify(data, null, 2);
      } catch (err) {
        resBox.innerText = 'Error: ' + err.message;
      }
    }
  </script>
</body>
</html>
"""

# Default dummy profile serialized with pickle
class TelemetryProfile:
    def __init__(self, cluster="alpha-01", sample_rate=1000):
        self.cluster = cluster
        self.sample_rate = sample_rate

DEFAULT_B64 = base64.b64encode(pickle.dumps(TelemetryProfile())).decode('utf-8')

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, default_b64=DEFAULT_B64)

@app.route("/api/telemetry/import-profile", methods=["POST"])
def import_profile():
    data = request.get_json(silent=True) or {}
    b64_str = data.get("profile_data", "").strip()

    if not b64_str:
        return jsonify({"status": "error", "message": "Data profil tidak boleh kosong"}), 400

    try:
        raw_bytes = base64.b64decode(b64_str)
        # Insecure Deserialization Vulnerability
        obj = pickle.loads(raw_bytes)
        
        # If object is string or returned something
        output_info = str(obj)
        if hasattr(obj, "cluster"):
            output_info = f"Cluster: {obj.cluster}, Sample Rate: {obj.sample_rate}"

        return jsonify({
            "status": "success",
            "message": "Profil berhasil dimuat dan dide-serialisasi",
            "profile_summary": output_info
        })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Gagal de-serialisasi: {str(e)}"}), 400

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8012)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
