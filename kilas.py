#!/usr/bin/env python3
"""
=============================================================================
 KILAS_LAB: Kelas Interaktif Lab Analisis Siber
 Master Framework Runner & Interactive Lab Orchestrator
=============================================================================
"""

import os
import sys
import argparse
import time
import signal
import webbrowser
from core.config import LABS, LABS_BY_ID, PLATFORM_HOST, PLATFORM_PORT, LAB_HOST, target_url
from core.database import init_platform_db, get_platform_stats
from core.manager import process_manager
from dashboard.app import create_dashboard_app

BANNER = r"""
  _  _____ _        _    ____    _        _    ____  
 | |/ /_ _| |      / \  / ___|  | |      / \  | __ ) 
 | ' / | || |     / _ \ \___ \  | |     / _ \ |  _ \ 
 | . \ | || |___ / ___ \ ___) | | |___ / ___ \| |_) |
 |_|\_\___|_____/_/   \_\____/  |_____/_/   \_\____/ 
                                                     
  Kelas Interaktif Lab Analisis Siber (KILAS_LAB)
  Platform Belajar Web Pentest
  v1.0.0 | Ready for Kali Linux & Bug Bounty Practice
"""

def print_banner():
    print("\033[96m" + BANNER + "\033[0m")
    print("\033[90m" + "─" * 65 + "\033[0m")

def cli_interactive_menu():
    """Terminal interactive menu for running labs without browser if desired."""
    while True:
        print_banner()
        stats = get_platform_stats()
        print(f" \033[92m[STATUS]\033[0m Solved: {stats['solved_count']}/{stats['total_labs']} | Total Points: {stats['total_points']} PTS")
        print("\033[90m" + "─" * 65 + "\033[0m")
        print("  \033[93m[1]\033[0m Jalankan Platform Web CTF Dashboard (Port 5000) [Rekomendasi]")
        print("  \033[93m[2]\033[0m Daftar & Status Semua Lab")
        print("  \033[93m[3]\033[0m Start Lab Tertentu dari Terminal")
        print("  \033[93m[4]\033[0m Stop Lab Tertentu dari Terminal")
        print("  \033[93m[5]\033[0m Stop Semua Lab yang Sedang Berjalan")
        print("  \033[93m[0]\033[0m Keluar (Exit)")
        print("\033[90m" + "─" * 65 + "\033[0m")

        try:
            choice = input("\033[97mPilih menu [1-5, 0]: \033[0m").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nKeluar dari KILAS_LAB...")
            process_manager.stop_all()
            break

        if choice == "1":
            run_web_dashboard()
            break
        elif choice == "2":
            list_labs_status()
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "3":
            list_labs_status()
            try:
                num = input(f"\nMasukkan nomor lab yang ingin dijalankan (1-{len(LABS)}): ").strip()
                if num.isdigit() and 1 <= int(num) <= len(LABS):
                    target_lab = LABS[int(num) - 1]
                    print(f"Menjalankan {target_lab['name']}...")
                    success, msg = process_manager.start_lab(target_lab["id"])
                    print(f"\033[92m{msg}\033[0m" if success else f"\033[91m{msg}\033[0m")
                else:
                    print("Nomor lab tidak valid.")
            except Exception as e:
                print(f"Error: {e}")
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "4":
            list_labs_status()
            try:
                num = input(f"\nMasukkan nomor lab yang ingin dihentikan (1-{len(LABS)}): ").strip()
                if num.isdigit() and 1 <= int(num) <= len(LABS):
                    target_lab = LABS[int(num) - 1]
                    success, msg = process_manager.stop_lab(target_lab["id"])
                    print(f"\033[93m{msg}\033[0m")
                else:
                    print("Nomor lab tidak valid.")
            except Exception as e:
                print(f"Error: {e}")
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "5":
            print("Menghentikan semua lab...")
            process_manager.stop_all()
            print("Semua lab berhasil dihentikan.")
            time.sleep(1)
        elif choice == "0":
            print("\nMembersihkan proses dan keluar...")
            process_manager.stop_all()
            break

def list_labs_status():
    print("\n\033[94mDAFTAR LAB KILAS_LAB:\033[0m")
    print(f"\033[90mTarget host: {LAB_HOST} (dapat dipindai dari VM / OS lain di jaringan lokal)\033[0m")
    print(f"{'No':<3} | {'Port':<5} | {'Status':<10} | {'Tool / Teknik':<18} | {'Nama Lab'}")
    print("─" * 70)
    for idx, lab in enumerate(LABS, 1):
        status = process_manager.get_status(lab["id"])
        stat_str = "\033[92mRUNNING\033[0m" if status["running"] else "\033[90mSTOPPED\033[0m"
        print(f"{idx:<3} | {lab['port']:<5} | {stat_str:<19} | {lab['tool'][:17]:<18} | {lab['name']}")

def run_web_dashboard(auto_open_browser: bool = False):
    print_banner()
    print(f"\033[92m[+] KILAS_LAB Framework berhasil diinisialisasi.\033[0m")
    print(f"\033[92m[+] CTF Web Dashboard Portal aktif di: \033[1;97m{target_url(PLATFORM_PORT)}\033[0m")
    print(f"\033[92m[+] IP target (jaringan lokal): \033[1;97m{LAB_HOST}\033[0m \033[90m- setiap lab dapat dipindai dari VM / OS lain di jaringan yang sama.\033[0m")
    if LAB_HOST == "127.0.0.1":
        print("\033[93m[!] IP jaringan tidak terdeteksi (offline?). Set variabel KILAS_IP=<ip-host> agar lab dapat dipindai dari VM / OS lain.\033[0m")
    print(f"\033[90m[+] Tekan Ctrl+C untuk menghentikan platform dan semua lab aktif.\033[0m\n")

    if auto_open_browser:
        try:
            webbrowser.open(target_url(PLATFORM_PORT))
        except Exception:
            pass

    app = create_dashboard_app()

    def signal_handler(sig, frame):
        print("\n\033[93m[!] Sinyal shutdown diterima. Menghentikan semua lab aktif...\033[0m")
        process_manager.stop_all()
        print("\033[92m[✓] KILAS_LAB berhasil dimatikan dengan bersih. Sampai jumpa!\033[0m")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        app.run(host=PLATFORM_HOST, port=PLATFORM_PORT, debug=False)
    finally:
        process_manager.stop_all()

def main():
    parser = argparse.ArgumentParser(description="KILAS_LAB Framework Runner")
    parser.add_argument("--cli", action="store_true", help="Jalankan dalam mode Terminal Interaktif")
    parser.add_argument("--list", action="store_true", help="Tampilkan daftar semua lab")
    parser.add_argument("--start", type=str, help="Start lab spesifik (misal: lab_01_sqlmap)")
    parser.add_argument("--stop", type=str, help="Stop lab spesifik (misal: lab_01_sqlmap)")
    parser.add_argument("--stop-all", action="store_true", help="Stop semua lab yang sedang berjalan")
    parser.add_argument("--port", type=int, default=PLATFORM_PORT, help="Port untuk Dashboard Platform (default: 5000)")
    parser.add_argument("--no-browser", action="store_true", help="Jangan otomatis buka browser")
    args = parser.parse_args()

    init_platform_db()

    if args.list:
        list_labs_status()
        return

    if args.start:
        lab_id = args.start
        if lab_id in LABS_BY_ID:
            s, m = process_manager.start_lab(lab_id)
            print(m)
        else:
            print(f"Lab ID '{lab_id}' tidak ditemukan.")
        return

    if args.stop:
        lab_id = args.stop
        s, m = process_manager.stop_lab(lab_id)
        print(m)
        return

    if args.stop_all:
        process_manager.stop_all()
        print("Semua lab yang sedang berjalan telah dihentikan.")
        return

    if args.cli:
        cli_interactive_menu()
    else:
        # Default behavior: run Web Dashboard Platform
        run_web_dashboard(auto_open_browser=not args.no_browser)

if __name__ == "__main__":
    main()
