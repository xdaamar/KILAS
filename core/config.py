# KILAS_LAB (Kelas Interaktif Lab Analisis Siber)
# Core Configuration & Lab Catalog

import os
import hashlib

# Ensure local loopback requests bypass any sandbox/system proxies
os.environ["no_proxy"] = "127.0.0.1,localhost,0.0.0.0,::1,*"
os.environ["NO_PROXY"] = "127.0.0.1,localhost,0.0.0.0,::1,*"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
WORDLISTS_DIR = os.path.join(BASE_DIR, "wordlists")
os.makedirs(DATA_DIR, exist_ok=True)

PLATFORM_HOST = "127.0.0.1"
PLATFORM_PORT = 5000

# Secret salt used for one-way cryptographic flag hashing
FLAG_SALT = "KILAS_CYBER_ACADEMY_SALT_v1_2026"

def hash_flag(flag_text: str) -> str:
    """Produces SHA-256 salted hash of the flag for zero-leak storage."""
    return hashlib.sha256((FLAG_SALT + flag_text.strip()).encode()).hexdigest()

LABS = [
    # -------------------------------------------------------------
    # CATEGORY 1: KALI LINUX TOOLS LABS (5 LABS)
    # -------------------------------------------------------------
    {
        "id": "lab_01_sqlmap",
        "name": "Nexus Tech Commerce",
        "category": "Kali Linux Tools",
        "tool": "sqlmap",
        "difficulty": "Beginner - Intermediate",
        "port": 8001,
        "points": 100,
        "target_type": "E-Commerce Catalog",
        "synopsis": "Modern e-commerce platform with product filter & sort mechanisms vulnerable to SQL Injection.",
        "attack_surface": "GET /api/products?category=gaming&sort=price",
        "sub_topics": [
            "SQL Injection Detection & Parameter Fuzzing",
            "Bypassing Simple WAF/Filter Rules via Tamper Scripts",
            "Database Schema Enumeration with sqlmap (--dbs, --tables, --dump)",
            "Securing Database Queries using Prepared Statements (PDO / Parameterized)"
        ],
        "scenario": (
            "Nexus Tech adalah toko retail perangkat keras komputer daring. Sebagai seorang bug hunter, Anda "
            "diminta melakukan audit penetration testing. Di halaman katalog produk, fitur filter dan sorting "
            "mengirimkan parameter langsung ke query database SQLite internal tanpa validasi yang ketat. "
            "Eksploitasi celah ini menggunakan sqlmap untuk mengekstraksi tabel rahasia 'flag_vault' di database."
        ),
        "clues": [
            "Perhatikan parameter 'sort' atau 'category' pada endpoint URL /api/products.",
            "Coba jalankan: sqlmap -u \"http://127.0.0.1:8001/api/products?sort=price\" --batch --dbs",
            "Gunakan opsi dump tabel spesifik: sqlmap -u \"http://127.0.0.1:8001/api/products?sort=price\" -T flag_vault --dump"
        ],
        "raw_flag": "KILAS{sq1m4p_3xtr4ct_v4u1t_d8f20b9a1c}",
        "flag_hash": hash_flag("KILAS{sq1m4p_3xtr4ct_v4u1t_d8f20b9a1c}")
    },
    {
        "id": "lab_02_ffuf",
        "name": "FinTech Horizon Gateway",
        "category": "Kali Linux Tools",
        "tool": "ffuf / gobuster",
        "difficulty": "Intermediate",
        "port": 8002,
        "points": 150,
        "target_type": "FinTech Banking Portal",
        "synopsis": "Modern financial API gateway with hidden endpoints, custom headers, and sensitive backups.",
        "attack_surface": "Directory, File & Virtual Host Fuzzing (/api/v2/*, *.bak, *.json)",
        "sub_topics": [
            "Fuzzing Paths & Hidden Endpoints using FFUF / Gobuster",
            "Filtering Response Codes (-fc 404, 403, 301) and Match Sizes (-fs, -ms)",
            "Discovering Internal Developer Gateways & Leaked Backups",
            "Header-based Authentication Routing (X-Internal-Token)"
        ],
        "scenario": (
            "FinTech Horizon adalah portal perbankan digital. Sistem memiliki beberapa rute endpoint "
            "internal tersembunyi yang tidak tertaut di antarmuka navigasi. Pentester bertugas menemukan "
            "endpoint API tersembunyi serta file backup pengembang yang tertinggal di server menggunakan "
            "ffuf atau gobuster, kemudian mengakses vault transaksi internal."
        ),
        "clues": [
            "Gunakan ffuf untuk fuzzing direktori web: ffuf -u http://127.0.0.1:8002/FUZZ -w wordlists/endpoints.txt -mc 200,301,403",
            "Cari file konfigurasi atau backup dengan ekstensi: ffuf -u http://127.0.0.1:8002/FUZZ -w wordlists/endpoints.txt -e .bak,.json,.old -mc 200",
            "Ada endpoint rahasia di /api/v2/internal/vault yang membutuhkan header khusus 'X-Internal-Secret: fintech-dev-access-2026' yang bocor di file backup."
        ],
        "raw_flag": "KILAS{ffuf_d1r3ct0ry_fuzz_g4t3w4y_7c3a91e5}",
        "flag_hash": hash_flag("KILAS{ffuf_d1r3ct0ry_fuzz_g4t3w4y_7c3a91e5}")
    },
    {
        "id": "lab_03_hydra",
        "name": "Corporate Pulse HR Portal",
        "category": "Kali Linux Tools",
        "tool": "hydra",
        "difficulty": "Beginner - Intermediate",
        "port": 8003,
        "points": 100,
        "target_type": "Enterprise HR Directory",
        "synopsis": "Enterprise Staff & HR Portal vulnerable to user enumeration and credential brute-forcing.",
        "attack_surface": "POST /login (Username & Password Form)",
        "sub_topics": [
            "User Enumeration via Differential Response Analysis",
            "Configuring Hydra HTTP-POST Form Module",
            "Crafting Custom Wordlists & Credential Spraying",
            "Implementing Rate Limiting & Account Lockout Defense"
        ],
        "scenario": (
            "Corporate Pulse digunakan ribuan staf untuk absensi dan penggajian. Sistem login memiliki celah "
            "respons diferensial: jika username tidak ditemukan, sistem menampilkan pesan spesifik "
            "'Karyawan tidak terdaftar', sedangkan jika username benar tapi password salah, sistem "
            "menampilkan 'Kata sandi keliru'. Temukan akun staf yang sah, lalu gunakan Hydra untuk brute-force."
        ),
        "clues": [
            "Coba beberapa username dari wordlists/usernames.txt secara manual untuk mengamati perbedaan respons sistem.",
            "Username yang valid di sistem ini adalah 'hr.director' atau 'budi.santoso'.",
            "Jalankan hydra: hydra -l hr.director -P wordlists/passwords.txt 127.0.0.1 -s 8003 http-post-form \"/login:username=^USER^&password=^PASS^:Kata sandi keliru\""
        ],
        "raw_flag": "KILAS{hydr4_cr3d_spr4y_hr_p0rt41_3e4982a7}",
        "flag_hash": hash_flag("KILAS{hydr4_cr3d_spr4y_hr_p0rt41_3e4982a7}")
    },
    {
        "id": "lab_04_nikto",
        "name": "Medix Health Record System",
        "category": "Kali Linux Tools",
        "tool": "nikto / nuclei",
        "difficulty": "Intermediate",
        "port": 8004,
        "points": 120,
        "target_type": "Hospital Clinical Management",
        "synopsis": "Clinical record portal with dangerous server misconfigurations, debug endpoints, and path traversal.",
        "attack_surface": "Server Misconfigurations, /debug/env, /uploads/, Path Traversal",
        "sub_topics": [
            "Automated Web Vulnerability Scanning with Nikto",
            "Security Header Analysis (Missing CSP, HSTS, X-Frame-Options)",
            "Exposed Diagnostic & Debug Endpoints (/debug/server-status)",
            "Path Traversal (/view-report?file=) Vulnerabilities"
        ],
        "scenario": (
            "Medix Health adalah sistem rekam medis klinik rumah sakit. Server mengalami sejumlah miskonfigurasi "
            "keamanan serius: file debug sensitif terbuka ke publik, direktori uploads dapat di-listing, dan "
            "endpoint unduh laporan medis rentan terhadap Path Traversal. Gunakan Nikto untuk memindai server "
            "dan eksploitasi celah yang ditemukan untuk membaca catatan rahasia audit medis."
        ),
        "clues": [
            "Jalankan nikto: nikto -h http://127.0.0.1:8004",
            "Periksa temuan Nikto mengenai file debug di /debug/env atau parameter unduh di /api/download?file=...",
            "Coba manipulasi path traversal: /api/download?file=../../private/confidential_audit.txt"
        ],
        "raw_flag": "KILAS{n1kt0_m1sc0nf1g_p4th_tr4v3rs41_99c4d1}",
        "flag_hash": hash_flag("KILAS{n1kt0_m1sc0nf1g_p4th_tr4v3rs41_99c4d1}")
    },
    {
        "id": "lab_05_nmap",
        "name": "AeroLogix Cargo Tracker",
        "category": "Kali Linux Tools",
        "tool": "nmap",
        "difficulty": "Intermediate",
        "port": 8005,
        "points": 120,
        "target_type": "Logistics & Supply Chain",
        "synopsis": "Logistics operations tracking portal with hidden diagnostic services, API docs, and header bypass.",
        "attack_surface": "Service Enumeration, Hidden Swagger API Docs, Header Spoofing",
        "sub_topics": [
            "Web Service Banner Grabbing & Fingerprinting with Nmap (-sV -sC)",
            "Scanning Alternative Web Services & API Paths",
            "Analyzing HTTP Options, Headers, and Hidden API Docs",
            "Internal Access Header Spoofing (X-Origin-Host / X-Forwarded-For)"
        ],
        "scenario": (
            "AeroLogix mengelola pelacakan kargo internasional. Aplikasi web menyembunyikan dokumentasi "
            "API manajemen logistik internal di path yang tidak dipublikasikan. Gunakan Nmap script "
            "(http-enum, http-headers, http-methods) untuk menganalisis server, temukan rute tersembunyi "
            "dan gunakan header otorisasi internal untuk membaca manifest kargo rahasia militer."
        ),
        "clues": [
            "Jalankan nmap: nmap -p 8005 -sV --script http-enum,http-headers 127.0.0.1",
            "Periksa rute tersembunyi /api-docs atau /ops/system-diagnostics.",
            "Untuk mengakses manifest rahasia, kirim header 'X-Cargo-Privilege: operational-superadmin' ke endpoint /ops/cargo-manifest"
        ],
        "raw_flag": "KILAS{nm4p_s3rv1c3_3num_m4n1f3st_6b82f0}",
        "flag_hash": hash_flag("KILAS{nm4p_s3rv1c3_3num_m4n1f3st_6b82f0}")
    },

    # -------------------------------------------------------------
    # CATEGORY 2: MANUAL WEB PENTEST & BUG BOUNTY LABS (5 LABS)
    # -------------------------------------------------------------
    {
        "id": "lab_06_idor",
        "name": "SecureCloud Vault & Invoicing",
        "category": "Manual Web Pentest",
        "tool": "Burp Suite / Manual Request Tampering",
        "difficulty": "Beginner - Intermediate",
        "port": 8006,
        "points": 150,
        "target_type": "SaaS Cloud Storage & Billing",
        "synopsis": "B2B Cloud Drive and Invoice repository with Broken Object Level Authorization (IDOR).",
        "attack_surface": "GET /api/documents/<doc_id>, GET /invoice/download?id=INV-1002",
        "sub_topics": [
            "Identifying Insecure Direct Object References (IDOR)",
            "Predictable Sequential vs Obfuscated Identifiers",
            "Horizontal vs Vertical Privilege Escalation",
            "Implementing Context-Aware Object Ownership Checks"
        ],
        "scenario": (
            "SecureCloud adalah platform SaaS untuk penyimpanan dokumen dan faktur keuangan perusahaan. "
            "Saat Anda login sebagai 'user_guest', Anda hanya dapat melihat dokumen milik akun Anda sendiri. "
            "Namun, endpoint pengunduhan faktur menggunakan parameter ID numerik yang dapat ditebak tanpa "
            "memeriksa kepemilikan sesi. Temukan faktur rahasia milik Chief Financial Officer (CFO) yang "
            "berisi rincian kompensasi eksekutif."
        ),
        "clues": [
            "Login dengan akun demo: demo_user / password123. Perhatikan request saat Anda membuka invoice Anda di Network tab.",
            "URL dokumen Anda berbentuk: /api/invoice?id=1045. Apa yang terjadi jika ID diubah menjadi 1001 atau 1000?",
            "Periksa ID faktur 1001 yang merupakan nomor faktur akuisisi rahasia dewan direksi."
        ],
        "raw_flag": "KILAS{1d0r_fl4w_1nv01c3_3xp0sur3_22c8a9}",
        "flag_hash": hash_flag("KILAS{1d0r_fl4w_1nv01c3_3xp0sur3_22c8a9}")
    },
    {
        "id": "lab_07_logic",
        "name": "LuxeVault High-End Boutique",
        "category": "Manual Web Pentest",
        "tool": "Burp Suite / Browser DevTools / Python",
        "difficulty": "Intermediate",
        "port": 8007,
        "points": 200,
        "target_type": "Luxury E-Commerce Boutique",
        "synopsis": "Luxury jewelry shop vulnerable to negative quantity manipulation & price tampering.",
        "attack_surface": "POST /api/cart/add, POST /api/checkout",
        "sub_topics": [
            "Business Logic Vulnerabilities in E-Commerce Workflows",
            "Negative Quantity & Price Tampering Attacks",
            "Coupon Stacking & Race Condition Fundamentals",
            "Server-Side Price Validation and Idempotency"
        ],
        "scenario": (
            "LuxeVault menjual jam tangan mewah senilai ratusan juta rupiah. Akun Anda diberikan saldo awal "
            "sebesar Rp 500.000. Sebuah jam tangan 'Royal Tourbillon Diamond Edition' dijual seharga Rp 150.000.000. "
            "Sistem keranjang belanja menerima parameter 'quantity' dari klien tanpa validasi bilangan bulat positif "
            "pada sisi server, memungkinkan manipulasi total tagihan (teknik 'negative item balancing') atau manipulasi "
            "diskon kupon ganda. Beli jam tangan mewah tersebut hingga transaksi berhasil dan dapatkan sertifikat VIP!"
        ),
        "clues": [
            "Tambahkan item ke keranjang dan buka Network tab di browser DevTools atau Burp Suite HTTP history.",
            "Coba manipulasi request keranjang: Tambahkan 1 item mahal (Rp 150.000.000) dan item murah dengan kuantitas negatif, atau intercept checkout request.",
            "Sistem menerima kuantitas negatif untuk item aksesoris murah (misal: aksesoris strap kuantitas -150) sehingga total checkout menjadi Rp 0 atau di bawah saldo Anda!"
        ],
        "raw_flag": "KILAS{b1z_10g1c_pr1c3_t4mp3r_lux3_88f12d}",
        "flag_hash": hash_flag("KILAS{b1z_10g1c_pr1c3_t4mp3r_lux3_88f12d}")
    },
    {
        "id": "lab_08_ssrf",
        "name": "WebHook & Cloud PDF Forge",
        "category": "Manual Web Pentest",
        "tool": "Manual Pentesting / Web Browser / Netcat",
        "difficulty": "Intermediate - Hard",
        "port": 8008,
        "points": 200,
        "target_type": "Cloud Automation & PDF SaaS",
        "synopsis": "WebHook previewer & URL-to-PDF renderer vulnerable to Server-Side Request Forgery.",
        "attack_surface": "POST /api/fetch-preview, POST /api/generate-pdf?url=",
        "sub_topics": [
            "Understanding Server-Side Request Forgery (SSRF) Mechanics",
            "Bypassing Localhost/Private IP Blacklists (127.0.0.1, 0.0.0.0, DNS)",
            "Accessing Cloud Instance Metadata (169.254.169.254 simulation)",
            "Querying Internal Microservices & Admin Endpoints"
        ],
        "scenario": (
            "PDF Forge adalah layanan konversi web ke PDF dan webhook previewer. Pengguna dapat memasukkan URL "
            "halaman web untuk digenerate menjadi preview. Server memproses URL tersebut langsung dari backend. "
            "Meskipun terdapat filter sederhana yang memblokir kata 'localhost', filter tersebut memiliki kelemahan "
            "bypass. Arahkan server untuk memanggil endpoint internal rahasia di 'http://127.0.0.1:8008/internal/metadata/keys' "
            "untuk mendapatkan kredensial root instance cloud."
        ),
        "clues": [
            "Fitur preview mengirimkan parameter 'url' ke server: POST /api/fetch-preview.",
            "Jika Anda memasukkan 'http://localhost/something', server memblokirnya dengan pesan 'Blocked Host'.",
            "Coba gunakan representasi alternatif localhost seperti: 'http://127.0.0.1:8008/internal/metadata/keys', 'http://0.0.0.0:8008/internal/metadata/keys', atau 'http://[::1]:8008/internal/metadata/keys'."
        ],
        "raw_flag": "KILAS{ssrf_1nt3rn4l_m3t4d4t4_byp4ss_55a1e7}",
        "flag_hash": hash_flag("KILAS{ssrf_1nt3rn4l_m3t4d4t4_byp4ss_55a1e7}")
    },
    {
        "id": "lab_09_jwt",
        "name": "OmniAuth Single Sign-On",
        "category": "Manual Web Pentest",
        "tool": "CyberChef / jwt.io / Burp Suite",
        "difficulty": "Intermediate",
        "port": 8009,
        "points": 180,
        "target_type": "Enterprise SSO & Identity Provider",
        "synopsis": "SSO identity platform with JWT algorithm confusion ('none' alg & weak key forgery).",
        "attack_surface": "Bearer Token in Authorization Header / Cookie 'auth_token'",
        "sub_topics": [
            "Anatomy of JSON Web Tokens (Header.Payload.Signature)",
            "The Notorious 'alg': 'none' Vulnerability",
            "Brute-forcing Weak HMAC-SHA256 Signing Secrets",
            "Privilege Escalation via Role Claim Tampering"
        ],
        "scenario": (
            "OmniAuth adalah penyedia identitas terpusat (SSO) untuk portal eksekutif perusahaan. Setelah login, "
            "pengguna diberikan token JWT di cookie 'auth_token'. Backend memiliki kelemahan kritis: algoritma "
            "verifikasi menerima token yang memiliki header '\"alg\": \"none\"', serta kunci HMAC default yang "
            "sangat lemah ('secret123'). Rekayasa token JWT Anda agar memiliki payload '\"role\": \"executive_admin\"' "
            "untuk membuka Executive Strategic Dashboard yang dikunci."
        ),
        "clues": [
            "Login sebagai user biasa: 'guest_user' / 'guest123'. Buka Developer Tools -> Application -> Cookies dan periksa cookie 'auth_token'.",
            "Dekode JWT di jwt.io atau CyberChef. Amati bagian Header {'alg': 'HS256'} dan Payload {'username': 'guest_user', 'role': 'employee'}.",
            "Ubah 'role' menjadi 'executive_admin' dan ubah 'alg' menjadi 'none' (hilangkan signature di belakang titik kedua), atau gunakan signature dengan rahasia 'secret123'."
        ],
        "raw_flag": "KILAS{jwt_4lg_n0n3_f0rg3ry_3sc4l4t3_19d4b6}",
        "flag_hash": hash_flag("KILAS{jwt_4lg_n0n3_f0rg3ry_3sc4l4t3_19d4b6}")
    },
    {
        "id": "lab_10_xss",
        "name": "DevConnect Social Tech Forum",
        "category": "Manual Web Pentest",
        "tool": "Manual Browser / XSS Payloads",
        "difficulty": "Intermediate",
        "port": 8010,
        "points": 180,
        "target_type": "Developer Social Network & Forum",
        "synopsis": "Developer discussion board with filter bypass Stored XSS and automated Admin bot simulation.",
        "attack_surface": "POST /api/threads/create (Content & Comment Fields)",
        "sub_topics": [
            "Stored (Persistent) Cross-Site Scripting Fundamentals",
            "WAF & Regex Tag Filter Evasion (<script> stripped, <img>/svg vectors)",
            "Cookie Theft & Session Hijacking Mechanics",
            "Simulated Headless Admin Crawler Interactions"
        ],
        "scenario": (
            "DevConnect adalah forum komunitas programmer. Pengguna dapat membuat postingan dan memberikan komentar. "
            "Filter keamanan web melakukan sanitasi sederhana dengan menghapus tag '<script>', namun tidak memfilter "
            "event handler HTML5 seperti '<img src=x onerror=...>' atau SVG vectors. Selain itu, ada bot 'Admin Reviewer' "
            "yang secara otomatis memvalidasi postingan baru setiap 5 detik dengan session cookie 'admin_session_token'. "
            "Jalankan eksploitasi Stored XSS untuk mencuri cookie admin atau memicu bot admin mengekspos token rahasia ke thread."
        ),
        "clues": [
            "Buat postingan baru. Sistem memfilter kata '<script>', tetapi apakah sistem memfilter atribut HTML5?",
            "Coba payload: <img src=x onerror=\"document.getElementById('leak').innerText = document.cookie\"> atau kirim cookie admin ke endpoint /api/collector.",
            "Bot Admin secara otomatis membuka postingan baru dan memiliki cookie berisi flag rahasia KILAS{...}. Trik: buat payload yang menempelkan document.cookie ke komentar atau kirim via fetch('/api/log-leak?data=' + encodeURIComponent(document.cookie))."
        ],
        "raw_flag": "KILAS{st0r3d_xss_4dm1n_b0t_c00k13_77e31b}",
        "flag_hash": hash_flag("KILAS{st0r3d_xss_4dm1n_b0t_c00k13_77e31b}")
    }
]

# Quick map lookup by lab ID
LABS_BY_ID = {lab["id"]: lab for lab in LABS}
