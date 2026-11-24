import os
import time
import json
import base64
import hmac
import hashlib
import argparse
from flask import Flask, render_template_string, request, jsonify, make_response, redirect, url_for

app = Flask(__name__)
JWT_SECRET = "secret123"  # Weak HMAC secret

def b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode('utf-8').rstrip('=')

def b64url_decode(data: str) -> bytes:
    padding = '=' * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)

def create_jwt(payload: dict, alg: str = "HS256") -> str:
    header = {"alg": alg, "typ": "JWT"}
    h_b64 = b64url_encode(json.dumps(header).encode('utf-8'))
    p_b64 = b64url_encode(json.dumps(payload).encode('utf-8'))
    signing_input = f"{h_b64}.{p_b64}"
    
    if alg == "none":
        return f"{signing_input}."
    else:
        sig = hmac.new(JWT_SECRET.encode('utf-8'), signing_input.encode('utf-8'), hashlib.sha256).digest()
        return f"{signing_input}.{b64url_encode(sig)}"

def verify_jwt(token: str) -> dict:
    parts = token.split(".")
    if len(parts) < 2:
        return None
    try:
        header = json.loads(b64url_decode(parts[0]).decode('utf-8'))
        payload = json.loads(b64url_decode(parts[1]).decode('utf-8'))
        
        alg = header.get("alg", "").lower()
        if alg == "none":
            # Vulnerability: Accepts unsigned tokens with 'alg': 'none'
            return payload
        elif alg == "hs256":
            signing_input = f"{parts[0]}.{parts[1]}"
            expected_sig = b64url_encode(hmac.new(JWT_SECRET.encode('utf-8'), signing_input.encode('utf-8'), hashlib.sha256).digest())
            if len(parts) == 3 and hmac.compare_digest(parts[2], expected_sig):
                return payload
        return None
    except Exception:
        return None

HTML_LOGIN = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>OmniAuth &bull; Enterprise SSO & Identity Provider</title>
  <style>
    :root {
      --bg: #090e18; --surface: #10192a; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --indigo: #6366f1; --cyan: #06b6d4;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; width: 100%; max-width: 420px; padding: 2rem; }
    .brand { text-align: center; margin-bottom: 1.5rem; }
    input { width: 100%; background: #070c14; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; margin-bottom: 1rem; }
    button { width: 100%; background: var(--indigo); color: #fff; border: none; padding: 0.75rem; border-radius: 6px; font-weight: 600; cursor: pointer; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.75rem; font-size: 0.8rem; margin-top: 1.5rem; color: #c7d2fe; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.3rem; border-radius: 3px; }
  </style>
</head>
<body>
  <div class="card">
    <div class="brand">
      <h2 style="font-size:1.35rem;">🔐 OmniAuth Identity</h2>
      <p style="color:var(--muted);font-size:0.8rem;margin-top:0.2rem;">Single Sign-On Corporate Gateway</p>
    </div>

    <form method="POST" action="/login">
      <label style="font-size:0.8rem;color:var(--muted);display:block;margin-bottom:0.4rem;">Username</label>
      <input type="text" name="username" value="guest_user" required>
      <label style="font-size:0.8rem;color:var(--muted);display:block;margin-bottom:0.4rem;">Password</label>
      <input type="password" name="password" value="guest123" required>
      <button type="submit">Login SSO &rarr;</button>
    </form>

    <div class="hint-alert">
      <strong>🎯 Pentest Briefing:</strong> Login dengan akun demo <code>guest_user</code> / <code>guest123</code>. Periksa token JWT pada cookie <code>auth_token</code>. Backend menerima token dengan header <code>{"alg": "none"}</code> atau signature kunci default <code>secret123</code>. Modifikasi claim <code>"role": "executive_admin"</code>!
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
  <title>OmniAuth &bull; User Dashboard</title>
  <style>
    :root {
      --bg: #090e18; --surface: #10192a; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --indigo: #6366f1; --cyan: #06b6d4; --emerald: #10b981;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; padding: 2rem; }
    .container { max-width: 900px; margin: 0 auto; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; margin-bottom: 1.5rem; }
    .token-box { background: #050912; border: 1px solid var(--border); border-radius: 6px; padding: 1rem; font-family: monospace; font-size: 0.8rem; word-break: break-all; margin: 1rem 0; color: #a5b4fc; }
    .badge { padding: 0.25rem 0.6rem; border-radius: 4px; font-size: 0.8rem; font-weight: 700; }
    .badge-user { background: rgba(255,255,255,0.1); color: #cbd5e1; }
    .badge-admin { background: rgba(16,185,129,0.15); color: #34d399; }
    .btn { background: var(--indigo); color: #fff; padding: 0.5rem 1rem; border-radius: 6px; text-decoration: none; font-size: 0.85rem; font-weight: 600; display: inline-block; }
  </style>
</head>
<body>
  <div class="container">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1.5rem;">
      <h1 style="font-size:1.5rem;">OmniAuth Single Sign-On Portal</h1>
      <a href="/logout" style="color:#fb7185;text-decoration:none;font-size:0.85rem;">Logout</a>
    </div>

    <div class="card">
      <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:1rem;">
        <h3 style="font-size:1.2rem;">Profil Sesi Pengguna</h3>
        <span class="badge {% if user.role == 'executive_admin' %}badge-admin{% else %}badge-user{% endif %}">
          ROLE: {{ user.role }}
        </span>
      </div>

      <p style="color:var(--muted);font-size:0.9rem;">
        Pengguna: <strong>{{ user.username }}</strong>
      </p>

      <div style="margin-top:1.25rem;">
        <span style="font-size:0.8rem;color:var(--muted);">Cookie 'auth_token' JWT Anda saat ini:</span>
        <div class="token-box">{{ token }}</div>
      </div>

      <div style="margin-top:1.5rem;display:flex;gap:1rem;">
        <a href="/admin/executive-boardroom" class="btn">
          Masuk ke Executive Strategic Boardroom &rarr;
        </a>
      </div>
    </div>
  </div>
</body>
</html>
"""

HTML_BOARDROOM = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Executive Strategic Boardroom</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0e182b; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --emerald: #10b981; --gold: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; padding: 2rem; }
    .container { max-width: 900px; margin: 0 auto; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; }
    .flag-banner { background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.4); border-radius: 8px; padding: 1.25rem; margin-top: 1.5rem; }
    .flag-code { font-family: monospace; font-size: 1.25rem; font-weight: 700; color: #34d399; }
  </style>
</head>
<body>
  <div class="container">
    <a href="/" style="color:#94a3b8;text-decoration:none;font-size:0.85rem;">&larr; Kembali ke SSO Portal</a>
    
    <div class="card" style="margin-top:1rem;">
      <h1 style="color:var(--gold);font-size:1.6rem;margin-bottom:0.5rem;">👑 Restricted Executive Strategic Boardroom</h1>
      <p style="color:#94a3b8;font-size:0.9rem;">
        Otorisasi Tingkat Direksi Berhasil Terverifikasi melalui pemalsuan claim peran JWT (Role Escalation).
      </p>

      <div class="flag-banner">
        <div style="font-size:0.8rem;color:var(--emerald);text-transform:uppercase;margin-bottom:0.3rem;">Sovereign Security Flag:</div>
        <div class="flag-code">KILAS{jwt_4lg_n0n3_f0rg3ry_3sc4l4t3_19d4b6}</div>
      </div>
    </div>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    token = request.cookies.get("auth_token")
    if not token:
        return redirect(url_for("login"))
    user = verify_jwt(token)
    if not user:
        return redirect(url_for("login"))
    return render_template_string(HTML_DASHBOARD, user=user, token=token)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if username == "guest_user" and password == "guest123":
            payload = {
                "username": "guest_user",
                "role": "employee",
                "iat": int(time.time()),
                "exp": int(time.time()) + 86400
            }
            token = create_jwt(payload, alg="HS256")
            resp = make_response(redirect(url_for("index")))
            resp.set_cookie("auth_token", token)
            return resp

    return render_template_string(HTML_LOGIN)

@app.route("/admin/executive-boardroom")
def boardroom():
    token = request.cookies.get("auth_token")
    if not token:
        return "Unauthorized: Token tidak ditemukan", 401
    user = verify_jwt(token)
    if not user:
        return "Unauthorized: Token JWT tidak valid atau korup", 401

    if user.get("role") == "executive_admin":
        return render_template_string(HTML_BOARDROOM)
    else:
        return f"403 Forbidden: Akun Anda memiliki role '{user.get('role')}'. Diperlukan role 'executive_admin' untuk mengakses ruangan ini.", 403

@app.route("/logout")
def logout():
    resp = make_response(redirect(url_for("login")))
    resp.set_cookie("auth_token", "", expires=0)
    return resp

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8009)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
