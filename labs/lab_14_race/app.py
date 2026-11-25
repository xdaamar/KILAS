import os
import time
import argparse
from flask import Flask, render_template_string, request, jsonify, session

app = Flask(__name__)
app.secret_key = "apexpay_digital_wallet_race_condition_secret"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>ApexPay &bull; Digital Wallet & Cash Voucher Engine</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0f192b; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --emerald: #10b981; --gold: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.25rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.25rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: rgba(245,158,11,0.15); color: #fbbf24; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1000px; margin: 2rem auto; padding: 0 1.5rem; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.85rem 1rem; font-size: 0.85rem; margin-bottom: 1.5rem; color: #c7d2fe; }
    .layout { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; }
    .balance-box { background: #060b14; border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; margin-bottom: 1rem; }
    .bal-val { font-size: 1.8rem; font-weight: 800; color: var(--emerald); margin-top: 0.2rem; }
    input { width: 100%; background: #070c14; border: 1px solid var(--border); border-radius: 6px; padding: 0.75rem 1rem; color: #fff; font-size: 0.9rem; font-family: monospace; margin-bottom: 0.85rem; }
    button { width: 100%; background: var(--cyan); color: #000; border: none; padding: 0.75rem; border-radius: 6px; font-weight: 700; cursor: pointer; }
    button.btn-vip { background: var(--gold); margin-top: 0.5rem; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>⚡ ApexPay Mobile Wallet</span>
      <span class="badge">FINTECH-VOUCHER-GATEWAY</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">
      Status Akun: <strong style="color:#fff;">Member Reguler</strong>
    </div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing (Race Condition / Concurrency Limit Overrun):</strong> Voucher sambutan <code>NEWUSER100K</code> bernilai Rp 100.000 hanya boleh diklaim sekali. Toko VIP menjual Black Diamond Pass seharga Rp 500.000. Karena kode backend tidak memiliki mutex/database lock, kirim burst request paralel bersamaan untuk mengklaim voucher berulang kali hingga saldo mencukupi!
    </div>

    <div class="layout">
      <!-- Left: Wallet & Voucher -->
      <div class="card">
        <h2 style="font-size:1.15rem;margin-bottom:0.75rem;">Dompet Digital Anda</h2>
        
        <div class="balance-box">
          <span style="font-size:0.75rem;color:var(--muted);text-transform:uppercase;">Saldo E-Wallet Aktif</span>
          <div class="bal-val">Rp {{ "{:,}".format(balance).replace(',', '.') }}</div>
        </div>

        <h3 style="font-size:0.95rem;margin-bottom:0.4rem;">Klaim Promo Voucher</h3>
        <input type="text" id="voucher-code" value="NEWUSER100K" placeholder="Kode Voucher">
        <button type="button" onclick="redeemVoucher()">Klaim Saldo Voucher (Rp 100.000)</button>

        <button type="button" onclick="resetWallet()" style="background:rgba(255,255,255,0.06);color:var(--muted);margin-top:0.6rem;">Reset Saldo ke Nol</button>
      </div>

      <!-- Right: VIP Store -->
      <div class="card">
        <h2 style="font-size:1.15rem;margin-bottom:0.75rem;color:var(--gold);">💎 VIP Membership Store</h2>
        <p style="color:var(--muted);font-size:0.82rem;margin-bottom:1rem;">Dapatkan Kartu Keanggotaan Eksekutif Black Diamond:</p>

        <div style="background:#060b14;border:1px solid var(--border);border-radius:8px;padding:1.25rem;margin-bottom:1rem;">
          <h4 style="color:#fff;margin-bottom:0.2rem;">Black Diamond Executive VIP Pass</h4>
          <div style="font-size:1.2rem;font-weight:700;color:var(--gold);margin:0.3rem 0;">Rp 500.000</div>
          <p style="font-size:0.78rem;color:var(--muted);">Akses tak terbatas ke ruang brankas likuiditas bank.</p>
        </div>

        <button type="button" class="btn-vip" onclick="buyVip()">Beli VIP Pass Sekarang &rarr;</button>

        <div id="vip-result" style="margin-top:1.25rem;padding:1rem;background:#060a12;border-radius:6px;border:1px solid var(--border);font-family:monospace;font-size:0.85rem;display:none;"></div>
      </div>
    </div>
  </div>

  <script>
    async function redeemVoucher() {
      const code = document.getElementById('voucher-code').value.trim();
      const res = await fetch('/api/voucher/redeem', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({voucher_code: code})
      });
      const data = await res.json();
      alert(data.message);
      window.location.reload();
    }

    async function resetWallet() {
      await fetch('/api/wallet/reset', {method: 'POST'});
      window.location.reload();
    }

    async function buyVip() {
      const resBox = document.getElementById('vip-result');
      resBox.style.display = 'block';
      const res = await fetch('/api/store/buy-vip', {method: 'POST'});
      const data = await res.json();
      if (data.status === 'success') {
        resBox.style.borderColor = '#10b981';
        resBox.style.color = '#34d399';
        resBox.innerHTML = `<strong>${data.message}</strong><br><br>Flag: ${data.flag}`;
      } else {
        resBox.style.borderColor = '#f43f5e';
        resBox.style.color = '#fb7185';
        resBox.innerText = data.message;
      }
    }
  </script>
</body>
</html>
"""

# Global in-memory storage for user balances and redeemed state
WALLET_DATA = {
    "balance": 0,
    "redeemed_vouchers": set()
}

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, balance=WALLET_DATA["balance"])

@app.route("/api/voucher/redeem", methods=["POST"])
def redeem_voucher():
    data = request.get_json(silent=True) or {}
    code = data.get("voucher_code", "").strip()

    if code != "NEWUSER100K":
        return jsonify({"status": "error", "message": "Kode voucher tidak valid"}), 400

    # Race Condition Vulnerability:
    # Check is performed here
    if code in WALLET_DATA["redeemed_vouchers"]:
        return jsonify({"status": "error", "message": "Voucher ini sudah pernah diklaim sebelumnya!"}), 400

    # Simulating microsecond processing latency in web app
    time.sleep(0.08)

    # State update without mutex lock
    WALLET_DATA["balance"] += 100000
    WALLET_DATA["redeemed_vouchers"].add(code)

    return jsonify({
        "status": "success",
        "message": "Selamat! Saldo voucher Rp 100.000 berhasil ditambahkan.",
        "current_balance": WALLET_DATA["balance"]
    })

@app.route("/api/store/buy-vip", methods=["POST"])
def buy_vip():
    if WALLET_DATA["balance"] >= 500000:
        WALLET_DATA["balance"] -= 500000
        return jsonify({
            "status": "success",
            "message": "Transaksi Berhasil! Anda resmi menjadi Member Black Diamond VIP.",
            "flag": "KILAS{r4c3_c0nd1t10n_t0ct0u_v0uch3r_93f882}"
        })
    else:
        return jsonify({
            "status": "error",
            "message": f"Saldo tidak mencukupi! Diperlukan Rp 500.000, saldo Anda saat ini Rp {WALLET_DATA['balance']:,}"
        }), 400

@app.route("/api/wallet/reset", methods=["POST"])
def reset_wallet():
    WALLET_DATA["balance"] = 0
    WALLET_DATA["redeemed_vouchers"].clear()
    return jsonify({"status": "success"})

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8014)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
