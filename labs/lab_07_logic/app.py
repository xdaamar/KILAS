import os
import argparse
from flask import Flask, render_template_string, request, jsonify, session

app = Flask(__name__)
app.secret_key = "luxevault_boutique_secure_session"

PRODUCTS = {
    1: {"name": "Royal Tourbillon Diamond Chronograph", "price": 150000000, "category": "Haute Horlogerie", "icon": "💎"},
    2: {"name": "Monaco Gold Chrono Strap", "price": 250000, "category": "Accessories", "icon": "⌚"},
    3: {"name": "LuxeCare Microfiber Polish Cloth", "price": 50000, "category": "Care Kit", "icon": "✨"}
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>LuxeVault &bull; Haute Horlogerie & Fine Jewelry</title>
  <style>
    :root {
      --bg: #090c14; --surface: #101624; --border: rgba(255,255,255,0.08);
      --text: #f8fafc; --muted: #94a3b8; --gold: #f59e0b; --emerald: #10b981; --rose: #f43f5e;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.25rem 2.5rem; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-size: 1.35rem; font-weight: 800; letter-spacing: 0.05em; color: var(--gold); display: flex; align-items: center; gap: 0.5rem; }
    .container { max-width: 1200px; margin: 2rem auto; padding: 0 1.5rem; }
    .wallet-box { background: rgba(245,158,11,0.1); border: 1px solid rgba(245,158,11,0.3); border-radius: 8px; padding: 0.75rem 1.25rem; font-size: 0.88rem; color: #fde68a; }
    .hint-alert { background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.3); border-radius: 8px; padding: 0.85rem 1rem; font-size: 0.85rem; margin-bottom: 1.5rem; color: #c7d2fe; }
    .layout { display: grid; grid-template-columns: 2fr 1fr; gap: 2rem; }
    .product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 1.25rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.25rem; display: flex; flex-direction: column; justify-content: space-between; }
    .icon-box { font-size: 3rem; text-align: center; background: #070a12; border-radius: 8px; padding: 1.5rem; margin-bottom: 1rem; }
    .price { font-size: 1.2rem; font-weight: 700; color: var(--gold); margin: 0.4rem 0; }
    .btn { background: var(--gold); color: #000; border: none; padding: 0.65rem 1rem; border-radius: 6px; font-weight: 700; cursor: pointer; }
    .btn:hover { background: #d97706; }
    .cart-box { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; }
    .cart-item { display: flex; justify-content: space-between; padding: 0.6rem 0; border-bottom: 1px solid var(--border); font-size: 0.85rem; }
    .total-box { margin-top: 1rem; padding-top: 1rem; border-top: 2px solid var(--border); display: flex; justify-content: space-between; font-size: 1.1rem; font-weight: 700; }
    code { font-family: monospace; background: rgba(0,0,0,0.5); padding: 0.1rem 0.3rem; border-radius: 3px; }
  </style>
</head>
<body>
  <header>
    <div class="brand"><span>👑 LUXEVAULT</span><span style="font-size:0.75rem;color:var(--muted);font-weight:400;margin-left:0.5rem;">GENÈVE &bull; PARIS &bull; JAKARTA</span></div>
    <div class="wallet-box">
      Saldo Member Anda: <strong id="user-balance">Rp {{ "{:,}".format(balance).replace(',', '.') }}</strong>
    </div>
  </header>

  <div class="container">
    <div class="hint-alert">
      <strong>🎯 Pentest Briefing (Business Logic Vulnerability):</strong> Anda hanya memiliki saldo Rp 500.000, sedangkan jam tangan berlian berharga Rp 150.000.000. Sistem keranjang belanja menerima kuantitas negatif tanpa validasi bilangan bulat positif pada backend (POST <code>/api/cart/add</code>). Seimbangkan total keranjang agar &le; saldo Anda dan lakukan checkout!
    </div>

    <div class="layout">
      <!-- Products -->
      <div class="product-grid">
        {% for id, item in products.items() %}
        <div class="card">
          <div class="icon-box">{{ item.icon }}</div>
          <div style="font-size:0.75rem;color:var(--gold);text-transform:uppercase;">{{ item.category }}</div>
          <h3 style="font-size:1.05rem;margin:0.25rem 0;">{{ item.name }}</h3>
          <div class="price">Rp {{ "{:,}".format(item.price).replace(',', '.') }}</div>
          
          <div style="display:flex;gap:0.5rem;margin-top:0.75rem;">
            <input type="number" id="qty-{{ id }}" value="1" style="width:70px;background:#060a12;border:1px solid var(--border);color:#fff;border-radius:4px;padding:0.4rem;text-align:center;">
            <button class="btn" style="flex:1;" onclick="addToCart({{ id }})">+ Keranjang</button>
          </div>
        </div>
        {% endfor %}
      </div>

      <!-- Cart Drawer -->
      <div class="cart-box">
        <h3 style="font-size:1.15rem;margin-bottom:1rem;color:var(--gold);">🛒 Keranjang Pesanan</h3>
        
        <div id="cart-list">
          {% if cart %}
            {% for item in cart %}
            <div class="cart-item">
              <div>
                <strong>{{ item.name }}</strong>
                <div style="color:var(--muted);font-size:0.75rem;">Qty: {{ item.qty }} &times; Rp {{ "{:,}".format(item.price).replace(',', '.') }}</div>
              </div>
              <div>Rp {{ "{:,}".format(item.subtotal).replace(',', '.') }}</div>
            </div>
            {% endfor %}
          {% else %}
            <p style="color:var(--muted);font-size:0.85rem;">Keranjang Anda masih kosong.</p>
          {% endif %}
        </div>

        <div class="total-box">
          <span>Total Tagihan:</span>
          <span id="cart-total" style="color:var(--gold);">Rp {{ "{:,}".format(total).replace(',', '.') }}</span>
        </div>

        <button class="btn" style="width:100%;margin-top:1.25rem;padding:0.85rem;" onclick="checkout()">
          Proses Pembayaran (Checkout) &rarr;
        </button>
        <button class="btn" style="width:100%;margin-top:0.5rem;background:rgba(255,255,255,0.05);color:var(--muted);" onclick="clearCart()">
          Kosongkan Keranjang
        </button>

        <div id="receipt-box" style="display:none;margin-top:1.5rem;background:#060a12;border:1px solid var(--emerald);border-radius:8px;padding:1rem;">
          <h4 style="color:var(--emerald);margin-bottom:0.5rem;">🎉 Pembelian Berhasil Terkonfirmasi!</h4>
          <p style="font-size:0.82rem;color:var(--muted);margin-bottom:0.75rem;">Sertifikat Keaslian Royal VIP diterbitkan:</p>
          <div id="flag-display" style="font-family:monospace;font-size:0.95rem;color:#34d399;word-break:break-all;"></div>
        </div>
      </div>
    </div>
  </div>

  <script>
    async function addToCart(id) {
      const qtyInput = document.getElementById(`qty-${id}`);
      const qty = parseInt(qtyInput.value) || 1;
      
      const res = await fetch('/api/cart/add', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({item_id: id, quantity: qty})
      });
      const data = await res.json();
      if (data.status === 'success') {
        window.location.reload();
      } else {
        alert(data.message);
      }
    }

    async function clearCart() {
      await fetch('/api/cart/clear', {method: 'POST'});
      window.location.reload();
    }

    async function checkout() {
      const res = await fetch('/api/checkout', {method: 'POST'});
      const data = await res.json();
      if (data.status === 'success') {
        document.getElementById('receipt-box').style.display = 'block';
        document.getElementById('flag-display').innerText = data.certificate_flag;
      } else {
        alert('Gagal: ' + data.message);
      }
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    if "balance" not in session:
        session["balance"] = 500000  # Initial user wallet: Rp 500,000
    if "cart" not in session:
        session["cart"] = []

    cart_items = []
    total = 0
    for item in session["cart"]:
        prod = PRODUCTS.get(item["item_id"])
        if prod:
            sub = prod["price"] * item["qty"]
            total += sub
            cart_items.append({
                "name": prod["name"],
                "price": prod["price"],
                "qty": item["qty"],
                "subtotal": sub
            })

    return render_template_string(
        HTML_TEMPLATE,
        products=PRODUCTS,
        cart=cart_items,
        total=total,
        balance=session["balance"]
    )

@app.route("/api/cart/add", methods=["POST"])
def add_to_cart():
    # Flaw: No check for positive integer! Negative quantity accepted.
    data = request.get_json(silent=True) or {}
    item_id = int(data.get("item_id", 0))
    qty = int(data.get("quantity", 1))

    if item_id not in PRODUCTS:
        return jsonify({"status": "error", "message": "Produk tidak valid"}), 400

    if "cart" not in session:
        session["cart"] = []

    cart = session["cart"]
    cart.append({"item_id": item_id, "qty": qty})
    session["cart"] = cart
    session.modified = True

    return jsonify({"status": "success", "cart_size": len(cart)})

@app.route("/api/cart/clear", methods=["POST"])
def clear_cart():
    session["cart"] = []
    session.modified = True
    return jsonify({"status": "success"})

@app.route("/api/checkout", methods=["POST"])
def checkout():
    cart = session.get("cart", [])
    if not cart:
        return jsonify({"status": "error", "message": "Keranjang belanja kosong"}), 400

    total = 0
    has_luxury_watch = False

    for item in cart:
        prod = PRODUCTS.get(item["item_id"])
        if prod:
            total += prod["price"] * item["qty"]
            if item["item_id"] == 1 and item["qty"] > 0:
                has_luxury_watch = True

    balance = session.get("balance", 500000)

    # Flaw: If total <= balance and >= 0, or user balanced out luxury item with negative accessories
    if total <= balance and total >= 0:
        session["balance"] = balance - total
        session["cart"] = []
        session.modified = True

        if has_luxury_watch:
            return jsonify({
                "status": "success",
                "message": "Pesanan jam tangan mewah berhasil diproses!",
                "certificate_flag": "KILAS{b1z_10g1c_pr1c3_t4mp3r_lux3_88f12d}"
            })
        else:
            return jsonify({
                "status": "success",
                "message": "Transaksi berhasil, namun Anda belum membeli jam tangan mewah target.",
                "certificate_flag": "Target belum terpenuhi. Belilah jam tangan Royal Tourbillon Diamond Chronograph!"
            })
    else:
        return jsonify({
            "status": "error",
            "message": f"Saldo tidak mencukupi! Tagihan: Rp {total:,}, Saldo Anda: Rp {balance:,}"
        }), 400

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8007)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
