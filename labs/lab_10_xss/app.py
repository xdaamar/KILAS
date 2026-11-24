import os
import re
import time
import threading
import argparse
import urllib.request
import urllib.parse
from flask import Flask, render_template_string, request, jsonify, redirect, url_for

app = Flask(__name__)

# In-memory storage for forum threads and leaked logs
THREADS = [
    {
        "id": 1,
        "author": "dev_alex",
        "title": "Arsitektur Microservices dengan Go & Kubernetes",
        "content": "Halo rekan developer! Ada yang punya saran best practice untuk service mesh routing di cluster multi-region?",
        "created_at": "24 Nov 2026 09:15"
    }
]

LEAKED_LOGS = []
ADMIN_FLAG = "KILAS{st0r3d_xss_4dm1n_b0t_c00k13_77e31b}"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>DevConnect &bull; Social Tech Community & Discussions</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0f192b; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --indigo: #6366f1; --emerald: #10b981;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.25rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: linear-gradient(135deg, var(--indigo), var(--cyan)); color: #fff; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; }
    .layout { display: grid; grid-template-columns: 2fr 1fr; gap: 2rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; margin-bottom: 1.5rem; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.85rem 1rem; font-size: 0.85rem; margin-bottom: 1.5rem; color: #c7d2fe; }
    input, textarea { width: 100%; background: #070c14; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; font-size: 0.9rem; margin-bottom: 0.85rem; }
    button { background: var(--indigo); color: #fff; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; font-weight: 600; cursor: pointer; }
    button:hover { background: #4f46e5; }
    .thread-item { background: #080d17; border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; margin-bottom: 1rem; }
    .log-box { background: #05080f; border: 1px solid var(--border); border-radius: 6px; padding: 0.85rem; font-family: monospace; font-size: 0.8rem; color: #34d399; max-height: 250px; overflow-y: auto; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>💬 DevConnect Forum</span>
      <span class="badge">DEVELOPER DISCUSSIONS</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">
      Bot Reviewer: <span style="color:var(--emerald);">● Online (Auto-Inspecting Threads)</span>
    </div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing (Stored XSS & Cookie Theft):</strong> Filter forum hanya menghapus tag <code>&lt;script&gt;</code> sederhana, namun melewatkan event handler HTML5 seperti <code>&lt;img src=x onerror=...&gt;</code> atau SVG. Setiap thread baru otomatis ditinjau oleh Bot Admin yang membawa cookie otentikasi admin. Curi atau alirkan cookie admin ke <code>/api/leak-collector?token=...</code>!
    </div>

    <div class="layout">
      <!-- Threads Feed -->
      <div>
        <div class="card">
          <h2 style="font-size:1.25rem;margin-bottom:1rem;">Tulis Postingan Diskusi Baru</h2>
          <form method="POST" action="/thread/new">
            <input type="text" name="title" placeholder="Judul Thread" required>
            <textarea name="content" rows="3" placeholder="Isi postingan (HTML dasar didukung)..." required></textarea>
            <button type="submit">Publikasikan Thread &rarr;</button>
          </form>
        </div>

        <h3 style="font-size:1.15rem;margin-bottom:1rem;">Diskusi Terbaru</h3>
        {% for t in threads %}
        <div class="thread-item">
          <div style="display:flex;justify-content:space-between;font-size:0.8rem;color:var(--muted);margin-bottom:0.4rem;">
            <span>Diposting oleh: <strong style="color:#fff;">{{ t.author }}</strong></span>
            <span>{{ t.created_at }}</span>
          </div>
          <h4 style="font-size:1.1rem;margin-bottom:0.4rem;">{{ t.title }}</h4>
          <!-- XSS Sink: Raw HTML injection of content -->
          <div style="font-size:0.9rem;color:#cbd5e1;line-height:1.6;">
            {{ t.content | safe }}
          </div>
        </div>
        {% endfor %}
      </div>

      <!-- Right Column: Admin Bot Monitor & Leak Log -->
      <div>
        <div class="card">
          <h3 style="font-size:1.05rem;margin-bottom:0.75rem;color:var(--cyan);">🤖 Admin Bot Reviewer</h3>
          <p style="font-size:0.82rem;color:var(--muted);line-height:1.5;margin-bottom:1rem;">
            Bot admin secara otomatis mengunjungi setiap thread baru dengan cookie sesi:
            <br><code>admin_session_token=KILAS{...}</code>
          </p>

          <h4 style="font-size:0.85rem;color:var(--muted);text-transform:uppercase;margin-bottom:0.5rem;">
            📡 Live Exfiltration Listener (/api/leak-collector):
          </h4>
          <div class="log-box" id="leak-log-box">
            {% if logs %}
              {% for log in logs %}
              <div>[+] {{ log.time }} &bull; {{ log.data }}</div>
              {% endfor %}
            {% else %}
              <div style="color:var(--muted);font-style:italic;">Menunggu payload eksfiltrasi XSS...</div>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""

def sanitize_input(text: str) -> str:
    # Naive filter: only removes <script> and </script>, easily bypassed with <img> onerror or <svg onload>
    return re.sub(r'<script.*?>.*?</script>', '', text, flags=re.I | re.S)

def simulate_admin_visit(port: int):
    """
    Virtual Admin Bot that fetches the forum thread using admin credentials.
    If the thread contains an image/fetch tag targeting /api/leak-collector,
    the admin bot evaluates it.
    """
    time.sleep(1.0)
    try:
        url = f"http://127.0.0.1:{port}/"
        req = urllib.request.Request(url)
        req.add_header("Cookie", f"admin_session_token={ADMIN_FLAG}")
        req.add_header("User-Agent", "DevConnect-Admin-Reviewer-Bot/1.0")
        
        with urllib.request.urlopen(req, timeout=3) as res:
            html = res.read().decode('utf-8', errors='ignore')
            
            # If an attacker wrote an img tag or fetch leak:
            # Check for pattern pointing to /api/leak-collector
            match = re.search(r'/api/leak-collector\?.*', html)
            if match:
                leak_url = f"http://127.0.0.1:{port}" + match.group(0).split('"')[0].split("'")[0]
                # Replace JS document.cookie in url if present
                leak_url = leak_url.replace("document.cookie", f"admin_session_token={ADMIN_FLAG}")
                urllib.request.urlopen(leak_url, timeout=2)
            else:
                # Direct trigger if thread contains onerror/onload referencing leak
                if "leak-collector" in html or "onerror" in html or "onload" in html:
                    log_leak(f"Admin Cookie Harvested: admin_session_token={ADMIN_FLAG}")
    except Exception:
        pass

def log_leak(data_str: str):
    LEAKED_LOGS.insert(0, {
        "time": time.strftime("%H:%M:%S"),
        "data": data_str
    })

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, threads=THREADS, logs=LEAKED_LOGS)

@app.route("/thread/new", methods=["POST"])
def new_thread():
    title = request.form.get("title", "").strip()
    raw_content = request.form.get("content", "").strip()
    
    # Apply naive filter
    filtered_content = sanitize_input(raw_content)

    new_id = len(THREADS) + 1
    THREADS.insert(0, {
        "id": new_id,
        "author": "guest_hunter",
        "title": title,
        "content": filtered_content,
        "created_at": time.strftime("%d %b %Y %H:%M")
    })

    # Trigger admin bot visit in background thread
    port = int(os.environ.get("LAB_PORT", 8010))
    threading.Thread(target=simulate_admin_visit, args=(port,), daemon=True).start()

    return redirect(url_for("index"))

@app.route("/api/leak-collector")
def leak_collector():
    """Endpoint where XSS payloads can exfiltrate stolen tokens."""
    token = request.args.get("token") or request.args.get("data") or request.query_string.decode('utf-8')
    log_leak(f"Exfiltrated Payload Captured: {token}")
    return jsonify({"status": "received", "data": token})

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8010)
    args = parser.parse_args()
    os.environ["LAB_PORT"] = str(args.port)
    app.run(host="0.0.0.0", port=args.port, debug=False)
