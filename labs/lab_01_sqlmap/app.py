import os
import sqlite3
import argparse
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nexus.db")

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS products")
        cursor.execute("DROP TABLE IF EXISTS flag_vault")
        cursor.execute("DROP TABLE IF EXISTS users")

        cursor.execute("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT,
                category TEXT,
                price INTEGER,
                stock INTEGER,
                rating REAL,
                image TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE flag_vault (
                id INTEGER PRIMARY KEY,
                vault_key TEXT,
                flag_data TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                username TEXT,
                password TEXT,
                role TEXT
            )
        """)

        # Seed realistic tech store products
        products = [
            (1, "ProBook Titanium X1 32GB", "Laptops", 24500000, 14, 4.9, "💻"),
            (2, "Apex RTX 4080 Super OC", "Components", 18200000, 8, 4.8, "⚡"),
            (3, "UltraSync Curved Gaming Monitor 34\"", "Peripherals", 8900000, 22, 4.7, "🖥️"),
            (4, "MechMatrix Wireless Mechanical Keyboard", "Peripherals", 1850000, 45, 4.9, "⌨️"),
            (5, "QuantumShift Ergonomic Optical Mouse", "Peripherals", 950000, 60, 4.6, "🖱️"),
            (6, "HyperDrive Gen4 NVMe SSD 2TB", "Components", 2750000, 30, 4.8, "💾")
        ]
        cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?)", products)

        # Flag safely sealed in database
        cursor.execute("INSERT INTO flag_vault VALUES (1, 'NEXUS_FLAG_KEY_2026', 'KILAS{sq1m4p_3xtr4ct_v4u1t_d8f20b9a1c}')")
        cursor.execute("INSERT INTO users VALUES (1, 'admin', 'pbkdf2_sha256$nexus_admin_pw99', 'administrator')")
        conn.commit()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Nexus Tech Commerce &bull; High Performance Hardware</title>
  <style>
    :root {
      --bg: #090d14; --surface: #121927; --border: rgba(255,255,255,0.08);
      --text: #f1f5f9; --muted: #94a3b8; --cyan: #06b6d4; --indigo: #6366f1;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center; }
    .logo { font-size: 1.25rem; font-weight: 800; color: #fff; display: flex; align-items: center; gap: 0.5rem; }
    .badge { background: linear-gradient(135deg, var(--indigo), var(--cyan)); padding: 0.2rem 0.5rem; border-radius: 4px; font-size: 0.75rem; color: #fff; }
    .container { max-width: 1200px; margin: 2rem auto; padding: 0 1.5rem; }
    .filter-bar { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1rem 1.5rem; margin-bottom: 2rem; display: flex; gap: 1rem; align-items: center; flex-wrap: wrap; }
    select, button { background: #0a0e17; border: 1px solid var(--border); color: #fff; padding: 0.5rem 1rem; border-radius: 6px; font-size: 0.85rem; }
    button { background: var(--indigo); cursor: pointer; border: none; font-weight: 600; }
    button:hover { background: #4f46e5; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 1.5rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 1.25rem; transition: transform 0.2s; }
    .card:hover { transform: translateY(-3px); }
    .img-box { font-size: 3rem; background: #0b111e; border-radius: 8px; padding: 1.5rem; text-align: center; margin-bottom: 1rem; }
    .price { font-size: 1.25rem; font-weight: 700; color: var(--cyan); margin: 0.5rem 0; }
    .meta { font-size: 0.8rem; color: var(--muted); display: flex; justify-content: space-between; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 0.75rem 1rem; font-size: 0.82rem; margin-bottom: 1.5rem; color: #c7d2fe; }
    code { font-family: monospace; background: rgba(0,0,0,0.4); padding: 0.1rem 0.4rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="logo"><span>⚡ Nexus</span><span class="badge">E-COMMERCE STORE</span></div>
    <div style="font-size:0.85rem;color:var(--muted);">Katalog Resmi Hardware Komputer</div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Target Bug Bounty Lab:</strong> Fitur filter & sorting produk terhubung langsung ke backend database SQLite internal. Uji injeksi SQL menggunakan <code>sqlmap</code> pada parameter URL <code>sort</code> atau <code>category</code>.
    </div>

    <form class="filter-bar" method="GET" action="/">
      <label style="font-size:0.85rem;color:var(--muted);">Kategori:</label>
      <select name="category">
        <option value="">Semua Kategori</option>
        <option value="Laptops" {% if selected_cat == 'Laptops' %}selected{% endif %}>Laptops</option>
        <option value="Components" {% if selected_cat == 'Components' %}selected{% endif %}>Components</option>
        <option value="Peripherals" {% if selected_cat == 'Peripherals' %}selected{% endif %}>Peripherals</option>
      </select>

      <label style="font-size:0.85rem;color:var(--muted);margin-left:1rem;">Urutkan:</label>
      <select name="sort">
        <option value="price ASC" {% if selected_sort == 'price ASC' %}selected{% endif %}>Harga Terendah</option>
        <option value="price DESC" {% if selected_sort == 'price DESC' %}selected{% endif %}>Harga Tertinggi</option>
        <option value="rating DESC" {% if selected_sort == 'rating DESC' %}selected{% endif %}>Rating Tertinggi</option>
      </select>

      <button type="submit">Terapkan Filter</button>
    </form>

    <div class="grid">
      {% for item in products %}
      <div class="card">
        <div class="img-box">{{ item.image }}</div>
        <div style="font-size:0.75rem;color:var(--indigo);font-weight:700;text-transform:uppercase;">{{ item.category }}</div>
        <h3 style="font-size:1.05rem;margin:0.25rem 0;">{{ item.name }}</h3>
        <div class="price">Rp {{ "{:,}".format(item.price).replace(',', '.') }}</div>
        <div class="meta">
          <span>Stok: {{ item.stock }} unit</span>
          <span>⭐ {{ item.rating }} / 5.0</span>
        </div>
      </div>
      {% endfor %}
    </div>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "price ASC").strip()

    # Vulnerable SQL construction allowing sqlmap / manual union injection
    query = "SELECT * FROM products"
    if category:
        query += f" WHERE category = '{category}'"
    if sort:
        query += f" ORDER BY {sort}"

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            items = cursor.fetchall()
    except Exception as e:
        items = []

    return render_template_string(
        HTML_TEMPLATE,
        products=items,
        selected_cat=category,
        selected_sort=sort
    )

@app.route("/api/products")
def api_products():
    category = request.args.get("category", "")
    sort = request.args.get("sort", "price ASC")

    query = "SELECT id, name, category, price, stock, rating FROM products"
    if category:
        query += f" WHERE category = '{category}'"
    if sort:
        query += f" ORDER BY {sort}"

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            rows = [dict(r) for r in cursor.fetchall()]
        return jsonify({"status": "success", "data": rows})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()

    init_db()
    app.run(host="0.0.0.0", port=args.port, debug=False)
