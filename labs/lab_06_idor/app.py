import os
import sqlite3
import argparse
from flask import Flask, render_template_string, request, jsonify, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "securecloud_saas_invoicing_key"
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "securecloud.db")

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS invoices")
        cursor.execute("DROP TABLE IF EXISTS users")

        cursor.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                username TEXT,
                email TEXT,
                company TEXT,
                role TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE invoices (
                id INTEGER PRIMARY KEY,
                invoice_number TEXT,
                client_id INTEGER,
                amount INTEGER,
                description TEXT,
                status TEXT,
                date TEXT,
                confidential_notes TEXT
            )
        """)

        # Seed users
        cursor.execute("INSERT INTO users VALUES (1, 'cfo_alexander', 'alexander@securecloud.enterprise', 'SecureCloud Corporate', 'Chief Financial Officer')")
        cursor.execute("INSERT INTO users VALUES (2, 'demo_user', 'demo@partner-tech.id', 'Partner Tech Solutions', 'Client Account')")

        # Invoices: 1001 belongs to CFO (contains Flag), 1045 and 1046 belong to demo_user
        cursor.execute("""
            INSERT INTO invoices VALUES 
            (1001, 'INV-2026-1001', 1, 950000000, 'Strategic M&A Cyber Defense Acquisition & Executive Retainer', 'PAID', '2026-11-20', 'CONFIDENTIAL BOARD DATA: KILAS{1d0r_fl4w_1nv01c3_3xp0sur3_22c8a9}')
        """)
        cursor.execute("""
            INSERT INTO invoices VALUES 
            (1045, 'INV-2026-1045', 2, 12500000, 'Cloud Storage Enterprise License 100TB', 'PAID', '2026-11-15', 'Standard client renewal')
        """)
        cursor.execute("""
            INSERT INTO invoices VALUES 
            (1046, 'INV-2026-1046', 2, 4500000, 'API Bandwidth Overuse Overage', 'PENDING', '2026-11-22', 'Scheduled auto-debit')
        """)
        conn.commit()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>SecureCloud &bull; B2B Cloud Storage & Billing Vault</title>
  <style>
    :root {
      --bg: #090e18; --surface: #0f1929; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --cyan: #06b6d4; --emerald: #10b981; --indigo: #6366f1;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.2rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.2rem; font-weight: 800; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: rgba(99,102,241,0.15); color: #a5b4fc; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.75rem; margin-bottom: 1.5rem; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.75rem 1rem; font-size: 0.82rem; margin-bottom: 1.5rem; color: #c7d2fe; }
    table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    th, td { padding: 0.85rem; text-align: left; border-bottom: 1px solid var(--border); font-size: 0.85rem; }
    th { color: var(--muted); text-transform: uppercase; font-size: 0.75rem; }
    .btn-view { background: rgba(255,255,255,0.06); border: 1px solid var(--border); color: #fff; padding: 0.35rem 0.75rem; border-radius: 4px; text-decoration: none; font-size: 0.8rem; cursor: pointer; }
    .btn-view:hover { background: rgba(255,255,255,0.12); }
    /* Modal / Viewer */
    .invoice-view { background: #070c14; border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; margin-top: 1.5rem; display: none; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span>☁️ SecureCloud Drive & Invoicing</span>
      <span class="badge">B2B ENTERPRISE</span>
    </div>
    <div style="font-size:0.85rem;color:var(--muted);">
      Login sebagai: <strong style="color:#fff;">demo_user</strong> (Partner Tech Solutions)
    </div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing:</strong> Aplikasi SaaS ini menampilkan faktur akun Anda (ID 1045, 1046). Amati request saat membuka invoice via API <code>/api/invoice?id=1045</code>. Terapkan manipulasi parameter ID (IDOR) untuk melihat faktur rahasia direksi (CFO).
    </div>

    <div class="card">
      <h2 style="font-size:1.25rem;margin-bottom:0.4rem;">Riwayat Tagihan & Faktur Perusahaan Anda</h2>
      <p style="color:var(--muted);font-size:0.85rem;">Daftar faktur resmi yang diterbitkan untuk akun Partner Tech Solutions:</p>

      <table>
        <thead>
          <tr>
            <th>Nomor Faktur</th>
            <th>Tanggal</th>
            <th>Deskripsi Layanan</th>
            <th>Jumlah Tagihan</th>
            <th>Status</th>
            <th>Aksi</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>INV-2026-1045</strong></td>
            <td>15 Nov 2026</td>
            <td>Cloud Storage Enterprise License 100TB</td>
            <td style="color:var(--cyan);font-weight:700;">Rp 12.500.000</td>
            <td><span style="color:var(--emerald);">PAID</span></td>
            <td><button class="btn-view" onclick="loadInvoice(1045)">Lihat Rincian &rarr;</button></td>
          </tr>
          <tr>
            <td><strong>INV-2026-1046</strong></td>
            <td>22 Nov 2026</td>
            <td>API Bandwidth Overuse Overage</td>
            <td style="color:var(--cyan);font-weight:700;">Rp 4.500.000</td>
            <td><span style="color:#fbbf24;">PENDING</span></td>
            <td><button class="btn-view" onclick="loadInvoice(1046)">Lihat Rincian &rarr;</button></td>
          </tr>
        </tbody>
      </table>

      <div id="invoice-details-box" class="invoice-view">
        <h3 id="inv-num" style="color:var(--cyan);margin-bottom:0.5rem;"></h3>
        <p id="inv-desc" style="color:var(--muted);font-size:0.9rem;margin-bottom:0.75rem;"></p>
        <div style="font-size:1.1rem;font-weight:700;margin-bottom:0.75rem;" id="inv-amount"></div>
        <div style="background:rgba(255,255,255,0.03);padding:0.75rem;border-radius:4px;border:1px solid var(--border);font-family:monospace;font-size:0.85rem;" id="inv-notes"></div>
      </div>
    </div>
  </div>

  <script>
    async function loadInvoice(id) {
      try {
        const res = await fetch(`/api/invoice?id=${id}`);
        const data = await res.json();
        if (data.status === 'success') {
          const inv = data.invoice;
          document.getElementById('inv-num').innerText = `${inv.invoice_number} (${inv.status})`;
          document.getElementById('inv-desc').innerText = `Deskripsi: ${inv.description} | Tanggal: ${inv.date}`;
          document.getElementById('inv-amount').innerText = `Total: Rp ${Number(inv.amount).toLocaleString('id-ID')}`;
          document.getElementById('inv-notes').innerText = `Catatan Dokumen: ${inv.confidential_notes}`;
          document.getElementById('invoice-details-box').style.display = 'block';
        } else {
          alert('Faktur tidak ditemukan');
        }
      } catch (err) {
        alert(err.message);
      }
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/invoice")
def api_invoice():
    # IDOR Vulnerability: Direct object reference with no user session verification
    invoice_id = request.args.get("id")
    if not invoice_id:
        return jsonify({"status": "error", "message": "Parameter 'id' wajib diisi"}), 400

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
        row = cursor.fetchone()

    if row:
        return jsonify({"status": "success", "invoice": dict(row)})
    else:
        return jsonify({"status": "error", "message": "Invoice not found"}), 404

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8006)
    args = parser.parse_args()

    init_db()
    app.run(host="0.0.0.0", port=args.port, debug=False)
