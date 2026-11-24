from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import LABS, LABS_BY_ID, PLATFORM_HOST, PLATFORM_PORT
from core.database import (
    get_platform_stats, is_lab_solved, record_solve,
    is_clue_unlocked, unlock_clue, record_attempt
)
from core.crypto import verify_flag
from core.manager import process_manager

def create_dashboard_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )
    app.config["SECRET_KEY"] = "kilas_platform_secret_key_2026_super_session"

    @app.context_processor
    def inject_common():
        stats = get_platform_stats()
        return {
            "stats": stats,
            "labs": LABS
        }

    @app.route("/")
    def index():
        stats = get_platform_stats()
        labs_status = []
        for lab in LABS:
            status = process_manager.get_status(lab["id"])
            solved = is_lab_solved(lab["id"])
            labs_status.append({
                **lab,
                "is_running": status["running"],
                "is_solved": solved,
                "target_url": status["target_url"],
                "uptime": status["uptime_seconds"]
            })
            
        kali_labs = [l for l in labs_status if l["category"] == "Kali Linux Tools"]
        manual_labs = [l for l in labs_status if l["category"] == "Manual Web Pentest"]
        
        return render_template(
            "index.html",
            kali_labs=kali_labs,
            manual_labs=manual_labs,
            stats=stats
        )

    @app.route("/lab/<lab_id>")
    def lab_detail(lab_id):
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return redirect(url_for("index"))
            
        status = process_manager.get_status(lab_id)
        solved = is_lab_solved(lab_id)
        clue_unlocked = is_clue_unlocked(lab_id)
        
        return render_template(
            "lab_detail.html",
            lab=lab,
            status=status,
            solved=solved,
            clue_unlocked=clue_unlocked
        )

    # -------------------------------------------------------------
    # API ENDPOINTS
    # -------------------------------------------------------------
    @app.route("/api/lab/start/<lab_id>", methods=["POST"])
    def api_start_lab(lab_id):
        success, msg = process_manager.start_lab(lab_id)
        status = process_manager.get_status(lab_id)
        return jsonify({
            "success": success,
            "message": msg,
            "status": status
        })

    @app.route("/api/lab/stop/<lab_id>", methods=["POST"])
    def api_stop_lab(lab_id):
        success, msg = process_manager.stop_lab(lab_id)
        status = process_manager.get_status(lab_id)
        return jsonify({
            "success": success,
            "message": msg,
            "status": status
        })

    @app.route("/api/lab/status/<lab_id>", methods=["GET"])
    def api_lab_status(lab_id):
        status = process_manager.get_status(lab_id)
        return jsonify(status)

    @app.route("/api/lab/unlock-clue/<lab_id>", methods=["POST"])
    def api_unlock_clue(lab_id):
        lab = LABS_BY_ID.get(lab_id)
        if not lab:
            return jsonify({"success": False, "message": "Lab tidak ditemukan"}), 404
            
        unlock_clue(lab_id)
        return jsonify({
            "success": True,
            "clues": lab["clues"],
            "message": "Clue berhasil dibuka!"
        })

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

        if is_valid:
            record_solve(lab_id, lab["points"])
            stats = get_platform_stats()
            return jsonify({
                "success": True,
                "message": f"FLAG BENAR! Anda berhasil menyelesaikan {lab['name']} (+{lab['points']} Pts)!",
                "points_awarded": lab["points"],
                "stats": stats
            })
        else:
            return jsonify({
                "success": False,
                "message": "Flag tidak valid atau keliru. Periksa kembali eksploitasi Anda!"
            }), 400

    @app.route("/api/platform/status", methods=["GET"])
    def api_platform_status():
        stats = get_platform_stats()
        all_status = {lab["id"]: process_manager.get_status(lab["id"]) for lab in LABS}
        return jsonify({
            "stats": stats,
            "labs": all_status
        })

    return app

if __name__ == "__main__":
    app = create_dashboard_app()
    app.run(host=PLATFORM_HOST, port=PLATFORM_PORT, debug=False)
