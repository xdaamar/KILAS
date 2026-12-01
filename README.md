```
██╗  ██╗██╗██╗      █████╗ ███████╗   ██╗      █████╗ ██████╗ 
██║ ██╔╝██║██║     ██╔══██╗██╔════╝   ██║     ██╔══██╗██╔══██╗
█████╔╝ ██║██║     ███████║███████╗   ██║     ███████║██████╔╝
██╔═██╗ ██║██║     ██╔══██║╚════██║   ██║     ██╔══██║██╔══██╗
██║  ██╗██║███████╗██║  ██║███████║   ███████╗██║  ██║██████╔╝
╚═╝  ╚═╝╚═╝╚══════╝╚═╝  ╚═╝╚══════╝   ╚══════╝╚═╝  ╚═╝╚═════╝ 
```

<p align="center"><strong>KELAS INTERAKTIF LAB ANALISIS SIBER</strong><br>Platform belajar web penetration testing untuk latihan eksploitasi aplikasi web secara aman.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.8+" height="20">
  <img src="https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux" height="20">
  <img src="https://img.shields.io/badge/Windows-0078D6?style=flat-square" alt="Windows" height="20">
  <img src="https://img.shields.io/badge/Kali_Linux_Ready-557C94?style=flat-square&logo=kalilinux&logoColor=white" alt="Kali Linux Ready" height="20">
  <img src="https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask" height="20">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite" height="20">
  <img src="https://img.shields.io/badge/OWASP_Top_10-000000?style=flat-square&logo=owasp&logoColor=white" alt="OWASP Top 10" height="20">
  <img src="https://img.shields.io/badge/Burp_Suite-FF6633?style=flat-square&logo=burpsuite&logoColor=white" alt="Burp Suite" height="20">
  <img src="https://img.shields.io/badge/JWT_Labs-000000?style=flat-square&logo=jsonwebtokens&logoColor=white" alt="JWT Labs" height="20">
  <img src="https://img.shields.io/badge/Labs-15-2ea44f?style=flat-square" alt="15 Labs" height="20">
  <img src="https://img.shields.io/badge/Total_Poin-2460-2ea44f?style=flat-square" alt="Total Poin 2460" height="20">
</p>

---

## <img src="https://cdn-icons-png.flaticon.com/128/9469/9469696.png" width="24" valign="middle" alt="security"> Tentang KILAS_LAB

KILAS_LAB adalah platform CTF (Capture The Flag) lokal yang menyediakan 15 skenario web yang sengaja dibuat rentan. Setiap target meniru arsitektur aplikasi produksi: e-commerce, perbankan digital, sistem rekam medis, logistik kargo, SaaS cloud, hingga dompet aset kripto.

Alurnya sederhana: jalankan platform, pilih lab, eksploitasi target dengan tools Kali Linux atau eksploitasi manual, lalu submit flag untuk mencatat progres. Flag diverifikasi secara kriptografis dan seluruh progres tersimpan di database lokal.

Dua kategori materi tersedia:

- **Kali Linux Tools (5 lab)**, eksploitasi terautomasi dengan `sqlmap`, `ffuf`/`gobuster`, `hydra`, `nikto`/`nuclei`, dan `nmap`.
- **Manual Web Pentest (10 lab)**, eksploitasi manual: IDOR, business logic, SSRF, JWT, Stored XSS, SSTI, insecure deserialization, command injection, race condition, dan CSRF.

---

## <img src="https://cdn-icons-png.flaticon.com/128/14/14963.png" width="24" valign="middle" alt="features"> Fitur

- **Runner lintas platform** berjalan di Linux maupun Windows tanpa perubahan kode.
- **Target dapat dipindai dari jaringan lokal**. Dashboard dan seluruh lab listen di semua interface; IP host terdeteksi otomatis sehingga VM Kali atau OS lain bisa langsung mengarahkan tools ke sana.
- **Orkestrasi lab dinamis**: tombol Start/Stop di dashboard mengelola proses target per lab secara terisolasi, lengkap dengan health check port dan pembersihan proses saat shutdown.
- **Sistem clue progresif**: petunjuk metodologi terkunci secara default, dibuka hanya saat pembelajar benar-benar membutuhkan arahan.
- **Penyimpanan flag satu arah**: flag disimpan sebagai hash SHA-256 ber-salt, dibandingkan dengan `hmac.compare_digest` untuk mencegah timing attack.
- **Mode ganda**: dashboard web di browser atau menu interaktif di terminal (`--cli`).
- **Dependensi minimal**: Python 3, Flask, dan SQLite. Tanpa Docker, tanpa database server eksternal.

---

## <img src="https://cdn-icons-png.flaticon.com/128/656/656836.png" width="24" valign="middle" alt="architecture"> Arsitektur & Port

```
[ KILAS_LAB Framework ]
       |
       |-- kilas.py (Runner & Process Manager)
       |-- data/kilas_platform.db (Progres solve & clue)
       |
       |-- [PORT 5000] CTF Web Dashboard Portal
       |
       |-- [PORT 8001] Lab 01: Nexus Tech Store        (SQL Injection via Filter/Sort)
       |-- [PORT 8002] Lab 02: FinTech Horizon         (Endpoint & Backup Fuzzing)
       |-- [PORT 8003] Lab 03: Corporate Pulse HR      (Staff Auth Brute-Force)
       |-- [PORT 8004] Lab 04: Medix Health Record     (Nikto Audit & Path Traversal)
       |-- [PORT 8005] Lab 05: AeroLogix Cargo         (Service Enum & Header Bypass)
       |-- [PORT 8006] Lab 06: SecureCloud Drive       (IDOR Invoice Extraction)
       |-- [PORT 8007] Lab 07: LuxeVault Boutique      (Business Logic Price Tampering)
       |-- [PORT 8008] Lab 08: PDF Forge Hub           (SSRF Localhost Filter Bypass)
       |-- [PORT 8009] Lab 09: OmniAuth SSO            (JWT 'none' Algorithm Forgery)
       |-- [PORT 8010] Lab 10: DevConnect Forum        (Stored XSS & Admin Bot)
       |-- [PORT 8011] Lab 11: MailCraft Automation    (Server-Side Template Injection)
       |-- [PORT 8012] Lab 12: DataMesh Telemetry      (Insecure Python Deserialization)
       |-- [PORT 8013] Lab 13: NetGuard Console        (OS Command Injection & Space Bypass)
       |-- [PORT 8014] Lab 14: ApexPay Wallet          (Race Condition Voucher)
       `-- [PORT 8015] Lab 15: CryptoVault Custody     (CSRF State Change & Victim Bot)
```

---

## <img src="https://cdn-icons-png.flaticon.com/128/216/216281.png" width="24" valign="middle" alt="labs"> Katalog Lab

### Kategori 1: Kali Linux Tools Labs

| No | Lab ID | Target Web | Tool Utama | Port | Poin | Tingkat | Fokus Materi |
|:--:|:---|:---|:---|:---:|:---:|:---:|:---|
| 01 | `lab_01_sqlmap` | Nexus Tech Commerce | `sqlmap` | 8001 | 100 | Beginner-Med | Parameter Fuzzing, UNION Extraction, Database Schema Dump |
| 02 | `lab_02_ffuf` | FinTech Horizon Gateway | `ffuf` / `gobuster` | 8002 | 150 | Intermediate | Hidden Endpoints, Backup Leakage (`.json`), Custom Headers |
| 03 | `lab_03_hydra` | Corporate Pulse HR Portal | `hydra` | 8003 | 100 | Beginner-Med | Differential Response, User Enumeration, Credential Spraying |
| 04 | `lab_04_nikto` | Medix Health Record System | `nikto` / `nuclei` | 8004 | 120 | Intermediate | Server Misconfig, Missing Headers, Exposed `/debug`, Path Traversal |
| 05 | `lab_05_nmap` | AeroLogix Cargo Tracker | `nmap` | 8005 | 120 | Intermediate | Banner Grabbing, Hidden Swagger Docs, Header Authorization |

### Kategori 2: Manual Web Pentest & Bug Bounty

| No | Lab ID | Target Web | Teknik Eksploitasi | Port | Poin | Tingkat | Fokus Materi |
|:--:|:---|:---|:---|:---:|:---:|:---:|:---|
| 06 | `lab_06_idor` | SecureCloud Vault & Invoicing | IDOR Tampering | 8006 | 150 | Beginner-Med | Broken Object Level Authorization, Sequential ID Fuzzing |
| 07 | `lab_07_logic` | LuxeVault High-End Boutique | Business Logic Flaw | 8007 | 200 | Intermediate | Negative Quantity Manipulation, Price Tampering |
| 08 | `lab_08_ssrf` | WebHook & Cloud PDF Forge | SSRF Filter Bypass | 8008 | 200 | Inter-Hard | Localhost Blacklist Evasion, Internal Metadata IAM |
| 09 | `lab_09_jwt` | OmniAuth Single Sign-On | JWT Claim Forgery | 8009 | 180 | Intermediate | JWT Structure, Alg `none` Attack, Role Claim Escalation |
| 10 | `lab_10_xss` | DevConnect Tech Forum | Stored XSS + Bot | 8010 | 180 | Intermediate | WAF Filter Bypass, Event Handler HTML5, Admin Bot Stealing |
| 11 | `lab_11_ssti` | MailCraft Campaign Automation | Jinja2 SSTI | 8011 | 200 | Intermediate | Sandbox Escape, Python MRO Traversal, RCE & File Read |
| 12 | `lab_12_deser` | DataMesh Telemetry Gateway | Insecure Deserialization | 8012 | 220 | Inter-Hard | Base64 Pickle Objects, `__reduce__` Code Execution |
| 13 | `lab_13_cmdi` | NetGuard NOC Console | OS Command Injection | 8013 | 160 | Beginner-Med | Command Chaining, Space Blacklist Bypass, File Extraction |
| 14 | `lab_14_race` | ApexPay Wallet & Voucher | Concurrency / TOCTOU | 8014 | 200 | Intermediate | Race Condition Limit Overrun, Parallel Bursting |
| 15 | `lab_15_csrf` | CryptoVault Asset Custody | CSRF State Change | 8015 | 180 | Intermediate | Missing Anti-CSRF Token, Victim Bot Simulation |

---

## <img src="https://cdn-icons-png.flaticon.com/128/1945/1945746.png" width="24" valign="middle" alt="installation"> Instalasi & 1-Click Run

### 1. Clone Repositori

```bash
git clone https://github.com/xdaamar/KILAS.git
cd KILAS
```

### 2. Pasang Dependensi (wajib, jalankan sebelum langkah lain)

Semua lab membutuhkan paket di `requirements.txt` (Flask, requests, PyJWT). Tanpa langkah ini,
dashboard maupun lab tidak akan bisa dijalankan.

```bash
# Linux / Kali / macOS
python3 -m pip install -r requirements.txt

# Windows (PowerShell)
python -m pip install -r requirements.txt
```

Butuh Python 3.8+. Cek versi dengan `python3 --version` (atau `python --version`).

### 3. Jalankan Platform

```bash
# Linux / Kali / macOS
python3 kilas.py

# Windows
python kilas.py
```

Terminal akan mencetak alamat dashboard beserta **IP target** hasil deteksi otomatis. IP tersebut
adalah alamat yang dipakai untuk memindai dari VM atau perangkat lain.

### 4. Mode Terminal Interaktif (Opsional)

```bash
python3 kilas.py --cli
```

### 5. Akses dari VM Kali Linux / OS Lain

Dashboard dan seluruh lab listen di `0.0.0.0` (semua interface), sehingga VM Kali atau OS lain di
jaringan yang sama dapat langsung memindainya. Alamat yang tampil di dashboard, halaman detail lab,
dan clue adalah IP host tempat lab berjalan, gunakan alamat itu sebagai target tools.

| Mode jaringan VM | Alamat host yang dipakai Kali |
|:---|:---|
| Bridged | IP LAN dari router (mis. `192.168.0.100`) |
| NAT | Gateway NAT hypervisor (VirtualBox: `10.0.2.2`) |
| Host-only | IP adapter virtual host (VirtualBox: `192.168.56.1`) |

Deteksi IP memerlukan route keluar. Jika lab berjalan di mesin offline atau interface terdeteksi
salah (VPN aktif, adapter host-only), paksa alamat tertentu lewat variabel `KILAS_IP`:

```bash
KILAS_IP=192.168.56.1 python3 kilas.py              # Linux
$env:KILAS_IP = "192.168.56.1"; python kilas.py     # Windows (PowerShell)
```

Pastikan firewall host mengizinkan inbound TCP ke `python`/`python3` pada port 5000 dan 8001-8015.
Windows menampilkan prompt *Allow access* pada eksekusi pertama.

---

## <img src="https://cdn-icons-png.flaticon.com/128/216/216281.png" width="24" valign="middle" alt="labs"> Cara Setup Lab

Prasyarat: **langkah instalasi di atas sudah selesai**, terutama
`python3 -m pip install -r requirements.txt`.

### 1. Jalankan lab dari dashboard

1. Buka `http://<IP-HOST>:5000` (alamat tercetak di terminal saat platform start).
2. Klik **▶ Start Lab** pada kartu lab, atau buka **Detail & Clue → Jalankan Lab Sekarang**.
3. Tunggu status berubah menjadi **Target Aktif · Port 80xx**, lalu klik **Buka Target →**.

### 2. Atau jalankan lab dari terminal

```bash
python3 kilas.py --list                 # daftar lab beserta status port
python3 kilas.py --start lab_03_hydra   # jalankan satu lab tertentu
python3 kilas.py --stop lab_03_hydra    # hentikan lab tertentu
python3 kilas.py --stop-all             # hentikan semua lab sekaligus
```

### 3. Siapkan tools serangan (bila hydra/ffuf/... belum terpasang)

Di Kali Linux sebagian besar sudah bawaan; jika belum, pasang dulu:

```bash
sudo apt update
sudo apt install -y hydra wordlists ffuf nikto nmap sqlmap
```

| Lab | Tool utama | Catatan setup |
|:---|:---|:---|
| 01 sqlmap, 04 nikto, 05 nmap | `sqlmap`, `nikto`, `nmap` | bawaan Kali |
| 02 ffuf | `ffuf` atau `gobuster` | `sudo apt install ffuf` |
| 03 hydra | `hydra` + `rockyou.txt` | `sudo apt install hydra wordlists` → `/usr/share/wordlists/rockyou.txt` |
| 06–15 manual | browser + `curl` | tanpa instalasi tambahan |

### 4. Selesaikan lab & submit flag

1. Eksploitasi target hingga mendapat flag berformat `KILAS{...}`.
2. Buka halaman detail lab → masukkan flag di kolom **Submit Flag**.
3. Skor, progres, dan status solved tersimpan otomatis di `data/kilas_platform.db`.

### 5. Berhentikan lab

```bash
python3 kilas.py --stop lab_03_hydra    # satu lab
python3 kilas.py --stop-all             # semua lab
```

Atau klik **Stop** pada kartu lab di dashboard. Semua lab juga berhenti otomatis saat platform
(`kilas.py`) ditutup.

---

## <img src="https://cdn-icons-png.flaticon.com/128/13/13602.png" width="24" valign="middle" alt="hints"> Sistem Clue Progresif

Setiap halaman detail lab menyediakan petunjuk metodologi yang terkunci secara default. Membuka clue
memerlukan konfirmasi, dan isinya hanya mengarahkan teknik, parameter, dan perintah tools, tanpa
membocorkan flag. Tujuannya menjaga kebiasaan enumerasi mandiri sebelum mencari bantuan.

---

## <img src="https://cdn-icons-png.flaticon.com/128/21/21226.png" width="24" valign="middle" alt="flag security"> Keamanan Flag

1. **Auto-setup database**: setiap lab menginisialisasi database SQLite lokalnya saat runtime pertama.
2. **Salted hash satu arah**: flag tersimpan sebagai `SHA256(SALT + FLAG)`, tidak ada plaintext di repositori.
3. **Anti timing attack**: verifikasi jawaban memakai `hmac.compare_digest`.
4. **Format anti-bruteforce**: flag memakai token entropi tinggi, `KILAS{<teknik>_<hex>}`.

---

## <img src="https://cdn-icons-png.flaticon.com/128/6577/6577152.png" width="24" valign="middle" alt="cheatsheet"> Cheatsheet Tools Kali Linux

Ganti `<IP-HOST>` dengan alamat yang dicetak terminal saat platform berjalan.

### 1. SQLMap (Lab 01)

```bash
# Deteksi injeksi pada parameter kategori produk
sqlmap -u "http://<IP-HOST>:8001/api/products?category=Laptops" --batch --dbs

# Eksfiltrasi tabel flag rahasia
sqlmap -u "http://<IP-HOST>:8001/api/products?category=Laptops" -D nexus -T flag_vault --dump
```

### 2. FFUF / Gobuster (Lab 02)

```bash
# Fuzzing endpoint tersembunyi
ffuf -u http://<IP-HOST>:8002/FUZZ -w wordlists/endpoints.txt -mc 200,301,403

# Fuzzing file konfigurasi/backup
ffuf -u http://<IP-HOST>:8002/FUZZ -w wordlists/endpoints.txt -e .json,.bak,.old -mc 200
```

### 3. Hydra (Lab 03)

```bash
# Brute-force form HTTP POST portal staf HR dengan rockyou (password ada di
# belasan percobaan pertama, jadi hydra perlu beberapa puluh attempt)
hydra -l hr.director -P /usr/share/wordlists/rockyou.txt <IP-HOST> -s 8003 http-post-form \
  "/login:username=^USER^&password=^PASS^:Login gagal"

# Belum punya rockyou? Pakai wordlist bawaan lab dari target
curl -O http://<IP-HOST>:8003/wordlists/passwords.txt
hydra -l hr.director -P passwords.txt <IP-HOST> -s 8003 http-post-form \
  "/login:username=^USER^&password=^PASS^:Login gagal"
```

### 4. Nikto (Lab 04)

```bash
# Audit miskonfigurasi server dan file diagnostik
nikto -h http://<IP-HOST>:8004
```

### 5. Nmap (Lab 05)

```bash
# Enumerasi servis web dan pengambilan banner
nmap -p 8005 -sV --script http-enum,http-headers <IP-HOST>
```

---

## <img src="https://cdn-icons-png.flaticon.com/128/18/18558.png" width="24" valign="middle" alt="target"> Relevansi Bug Bounty

| Target Keterampilan | Manfaat Praktis |
|:---|:---|
| Automated Scanning | Menghemat waktu reconnaissance tahap awal dan menemukan exposed assets |
| Logic Flaw & Tampering | Menemukan celah logika dengan dampak terbesar |
| Privilege Escalation (IDOR/JWT) | Exploit horizontal & vertical admin bypass, akses data pelanggan lain (PII leakage) |
| SSRF | Eksplorasi layanan internal / intranet hingga eksfiltrasi instance metadata di cloud |

---

## <img src="https://cdn-icons-png.flaticon.com/128/8161/8161690.png" width="24" valign="middle" alt="roadmap"> Roadmap Pengembangan

- [x] Framework KILAS_LAB v1.0 dengan 1-click runner
- [x] CTF Web Dashboard & status manager lab
- [x] 5 lab tools Kali Linux (`sqlmap`, `ffuf`, `hydra`, `nikto`, `nmap`)
- [x] 10 lab manual web pentest (IDOR, Business Logic, SSRF, JWT, XSS, SSTI, Deserialization, Command Injection, Race Condition, CSRF)
- [x] Runner lintas platform (Linux & Windows) dengan target yang dapat dipindai dari jaringan lokal
- [ ] Profile Docker untuk isolasi lab per kontainer
- [ ] Integrasi video edukasi & materi silabus kelas KILAS

---

## Etika Penggunaan

Seluruh target pada repositori ini sengaja dibuat rentan sebagai media belajar. Jalankan platform
hanya di jaringan lab yang Anda kendalikan, dan jangan pernah mengarahkan tools ke sistem yang tidak
memiliki izin tertulis dari pemiliknya. Penggunaan di luar lingkungan lab melanggar hukum dan etika
profesi keamanan siber.

---

## Kontribusi & Kredit

Dikembangkan oleh **KILAS Cyber Security Team** untuk komunitas pentester Indonesia dan pegiat
keamanan siber.

- Repositori: [github.com/xdaamar/KILAS](https://github.com/xdaamar/KILAS)
- Ikon antarmuka dokumentasi: [Flaticon](https://www.flaticon.com/)
