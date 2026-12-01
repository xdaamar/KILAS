import os
import argparse
from flask import Flask, render_template_string, request, jsonify, redirect, url_for, session, send_file

app = Flask(__name__)
app.secret_key = "corporate_pulse_hr_session_secret_key"

# Wordlist bawaan lab, di folder wordlists/ pada root repo (3 level di atas file ini).
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORDLIST_PATH = os.path.join(REPO_ROOT, "wordlists", "passwords.txt")

HTML_LOGIN = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Corporate Pulse &bull; Staff & HR Enterprise Portal</title>
  <style>
    :root {
      --bg: #090e17; --surface: #111a2e; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --indigo: #6366f1; --rose: #f43f5e;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; }
    .login-card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; width: 100%; max-width: 420px; padding: 2rem; box-shadow: 0 20px 25px -5px rgba(0,0,0,0.5); }
    .brand { text-align: center; margin-bottom: 1.5rem; }
    .brand h2 { font-size: 1.35rem; font-weight: 800; color: #fff; }
    .brand p { font-size: 0.8rem; color: var(--muted); margin-top: 0.2rem; }
    .form-group { margin-bottom: 1.25rem; }
    label { display: block; font-size: 0.8rem; font-weight: 600; color: var(--muted); margin-bottom: 0.4rem; }
    input { width: 100%; background: #090d16; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; font-size: 0.88rem; }
    input:focus { outline: none; border-color: var(--indigo); }
    button { width: 100%; background: var(--indigo); color: #fff; border: none; padding: 0.75rem; border-radius: 6px; font-weight: 600; font-size: 0.88rem; cursor: pointer; margin-top: 0.5rem; }
    button:hover { background: #4f46e5; }
    .alert-error { background: rgba(244,63,94,0.15); border: 1px solid rgba(244,63,94,0.3); color: #fb7185; padding: 0.7rem; border-radius: 6px; font-size: 0.82rem; margin-bottom: 1.25rem; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.75rem; font-size: 0.78rem; margin-top: 1.5rem; color: #c7d2fe; }
    code { font-family: monospace; background: rgba(0,0,0,0.4); padding: 0.1rem 0.3rem; border-radius: 3px; }
  </style>
</head>
<body>
  <div class="login-card">
    <div class="brand">
      <h2>🏢 Corporate Pulse HR</h2>
      <p>Single Sign-On Staff Portal & Executive Directory</p>
    </div>

    {% if error %}
    <div class="alert-error">{{ error }}</div>
    {% endif %}

    <form method="POST" action="/login">
      <div class="form-group">
        <label>ID Karyawan / Username</label>
        <input type="text" name="username" placeholder="misal: hr.director" required value="{{ username or '' }}">
      </div>
      <div class="form-group">
        <label>Kata Sandi</label>
        <input type="password" name="password" placeholder="••••••••" required>
      </div>
      <button type="submit">Masuk ke Portal Staf</button>
    </form>

    <div class="hint-alert">
      <strong>🎯 Pentest Briefing:</strong>
      <ul style="margin:0.5rem 0 0 1.1rem; line-height:1.55;">
        <li><strong>Enumerasi user:</strong> respons diferensial membedakan <em>user tak terdaftar</em>
          (<code>Login gagal. Karyawan tidak terdaftar...</code>) vs <em>password salah</em>
          (<code>Login gagal. Kata sandi keliru...</code>).</li>
        <li><strong>Brute-force:</strong> setelah user sah ditemukan, jalankan hydra dengan wordlist rockyou
          (butuh beberapa puluh percobaan):
          <code>hydra -l hr.director -P /usr/share/wordlists/rockyou.txt &lt;IP-TARGET&gt; -s 8003 http-post-form "/login:username=^USER^&amp;password=^PASS^:Login gagal"</code></li>
        <li><strong>Belum punya rockyou?</strong> Ambil wordlist bawaan lab dari target:
          <code>curl -O http://&lt;IP-TARGET&gt;:8003/wordlists/passwords.txt</code></li>
      </ul>
    </div>
  </div>
</body>
</html>
"""

HTML_DASHBOARD = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Corporate Pulse &bull; Executive HR Dashboard</title>
  <style>
    :root {
      --bg: #090e17; --surface: #111a2e; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --emerald: #10b981; --amber: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; padding: 2rem; }
    .container { max-width: 900px; margin: 0 auto; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; margin-bottom: 1.5rem; }
    .flag-banner { background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.4); border-radius: 8px; padding: 1.25rem; margin-top: 1.5rem; }
    .flag-code { font-family: monospace; font-size: 1.2rem; font-weight: 700; color: #34d399; }
    .btn-logout { background: rgba(244,63,94,0.15); border: 1px solid rgba(244,63,94,0.3); color: #fb7185; padding: 0.4rem 0.8rem; border-radius: 6px; text-decoration: none; font-size: 0.85rem; }
  </style>
</head>
<body>
  <div class="container">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1.5rem;">
      <h1 style="font-size:1.5rem;">Selamat Datang, HR Director (Budi Santoso)</h1>
      <a href="/logout" class="btn-logout">Logout</a>
    </div>

    <div class="card">
      <h3 style="font-size:1.1rem;margin-bottom:0.5rem;">Direktori Penggajian Eksekutif & Kunci Otorisasi</h3>
      <p style="color:var(--muted);font-size:0.9rem;">
        Anda berhasil login dengan kredensial yang sah melalui teknik dictionary brute-force dengan Hydra.
      </p>

      <div class="flag-banner">
        <div style="font-size:0.8rem;color:var(--emerald);text-transform:uppercase;margin-bottom:0.3rem;">Kunci Akses Rahasia Staf (Flag):</div>
        <div class="flag-code">KILAS{hydr4_cr3d_spr4y_hr_p0rt41_3e4982a7}</div>
      </div>
    </div>
  </div>
</body>
</html>
"""

VALID_USERS = {
    "hr.director": "tinkerbell",
    "budi.santoso": "basketball"
}

@app.route("/")
def index():
    if session.get("logged_in"):
        return render_template_string(HTML_DASHBOARD)
    return redirect(url_for("login"))

@app.route("/wordlists/passwords.txt")
def bundled_wordlist():
    """Wordlist bawaan disajikan dari target agar lab tetap bisa di-solve dari mesin mana pun."""
    if not os.path.isfile(WORDLIST_PATH):
        return ("Wordlist bawaan tidak ditemukan di server. "
                "Pastikan folder wordlists/ ada di root repo.", 404, {"Content-Type": "text/plain; charset=utf-8"})
    return send_file(WORDLIST_PATH, mimetype="text/plain")

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("index"))

    error = None
    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # Vulnerable differential responses for user enumeration.
        # Kedua pesan gagal memuat token "Login gagal" agar string kegagalan hydra
        # cocok untuk semua jenis kegagalan (user tak dikenal maupun password salah).
        if username not in VALID_USERS:
            error = "Login gagal. Karyawan tidak terdaftar dalam direktori aktif."
        elif VALID_USERS[username] != password:
            error = "Login gagal. Kata sandi keliru untuk akun ini."
        else:
            session["logged_in"] = True
            session["username"] = username
            # 200 tanpa redirect: hydra menangkap login sukses hanya dari hilangnya
            # string kegagalan, sehingga tidak bergantung pada follow redirect.
            return render_template_string(HTML_DASHBOARD)

    return render_template_string(HTML_LOGIN, error=error, username=username)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8003)
    args = parser.parse_args()
    # threaded: hydra mengirim 16 koneksi paralel, server tunggal akan menyerialkan request
    app.run(host="0.0.0.0", port=args.port, debug=False, threaded=True)
