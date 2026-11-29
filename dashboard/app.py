import os
import sys
from flask import Flask, render_template, request, jsonify, redirect, url_for

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import LABS, LABS_BY_ID, PLATFORM_HOST, PLATFORM_PORT, LAB_HOST
from core.database import (
    get_platform_stats, get_solved_lab_ids, record_solve,
    is_clue_unlocked, unlock_clue, record_attempt, init_platform_db
)
from core.crypto import verify_flag
from core.manager import process_manager

def create_dashboard_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.jinja_env.globals["lab_host"] = LAB_HOST
    init_platform_db()

    def lab_cards():
        """One SQLite query and one parallel port probe for the whole catalog."""
        process_manager.refresh([lab["id"] for lab in LABS])
        solved = get_solved_lab_ids()
        cards = []
        for lab in LABS:
            status = process_manager.get_status(lab["id"])
            cards.append({
                **lab,
                "is_running": status["running"],
                "is_solved": lab["id"] in solved,
                "target_url": status["target_url"],
            })
        return cards, solved

    @app.route("/")
    def index():
        cards, solved = lab_cards()
        return render_template(
            "index.html",
            kali_labs=[c for c in cards if c["category_key"] == "tools"],
            manual_labs=[c for c in cards if c["category_key"] == "manual"],
            stats=get_platform_stats(solved),
        )

    @app.route("/lab/<lab_id>")
    def lab_detail(lab_id):
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return redirect(url_for("index"))

        process_manager.refresh([lab_id])
        solved = get_solved_lab_ids()
        return render_template(
            "lab_detail.html",
            lab=lab,
            status=process_manager.get_status(lab_id),
            solved=lab_id in solved,
            clue_unlocked=is_clue_unlocked(lab_id),
            stats=get_platform_stats(solved),
        )

    # -------------------------------------------------------------
    # API ENDPOINTS
    # -------------------------------------------------------------
    @app.route("/api/lab/start/<lab_id>", methods=["POST"])
    def api_start_lab(lab_id):
        success, msg = process_manager.start_lab(lab_id)
        return jsonify({"success": success, "message": msg,
                        "status": process_manager.get_status(lab_id)})

    @app.route("/api/lab/stop/<lab_id>", methods=["POST"])
    def api_stop_lab(lab_id):
        success, msg = process_manager.stop_lab(lab_id)
        return jsonify({"success": success, "message": msg,
                        "status": process_manager.get_status(lab_id)})

    @app.route("/api/lab/status/<lab_id>", methods=["GET"])
    def api_lab_status(lab_id):
        process_manager.refresh([lab_id])
        return jsonify(process_manager.get_status(lab_id))

    @app.route("/api/lab/unlock-clue/<lab_id>", methods=["POST"])
    def api_unlock_clue(lab_id):
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return jsonify({"success": False, "message": "Lab tidak ditemukan"}), 404

        unlock_clue(lab_id)
        return jsonify({"success": True, "clues": lab["clues"],
                        "message": "Clue berhasil dibuka!"})

    @app.route("/api/lab/submit-flag", methods=["POST"])
    def api_submit_flag():
        data = request.get_json(silent=True) or {}
        lab_id = data.get("lab_id")
        submitted_flag = data.get("flag", "").strip()

        if not lab_id or not submitted_flag:
            return jsonify({"success": False, "message": "Lab ID dan Flag tidak boleh kosong"}), 400

        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return jsonify({"success": False, "message": "Lab tidak terdaftar"}), 404

        is_valid = verify_flag(lab_id, submitted_flag)
        record_attempt(lab_id, submitted_flag, is_valid)

        if not is_valid:
            return jsonify({"success": False,
                            "message": "Flag tidak valid atau keliru. Periksa kembali eksploitasi Anda!"}), 400

        record_solve(lab_id, lab["points"])
        return jsonify({
            "success": True,
            "message": f"FLAG BENAR! Anda berhasil menyelesaikan {lab['name']} (+{lab['points']} Pts)!",
            "points_awarded": lab["points"],
            "stats": get_platform_stats(),
        })

    @app.route("/api/platform/status", methods=["GET"])
    def api_platform_status():
        process_manager.refresh()
        solved = get_solved_lab_ids()
        return jsonify({
            "stats": get_platform_stats(solved),
            "labs": {lab["id"]: process_manager.get_status(lab["id"]) for lab in LABS},
        })

    return app

if __name__ == "__main__":
    create_dashboard_app().run(host=PLATFORM_HOST, port=PLATFORM_PORT, debug=False)