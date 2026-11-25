# 🛡️ KILAS_LAB &mdash; Kelas Interaktif Lab Analisis Siber

> **Platform Latihan Web Pentest, Persiapan LKS SMK Cyber Security, dan Bug Bounty Mindset Accelerator.**  
> *Satu Kali Run, Desain Target Realistis, Siap Uji dengan Tools Kali Linux Maupun Eksploitasi Manual.*

---

## 📑 Daftar Isi
1. [Tentang KILAS_LAB](#-tentang-kilas_lab)
2. [Fitur Unggulan](#-fitur-unggulan)
3. [Arsitektur Sistem & Alokasi Port](#-arsitektur-sistem--alokasi-port)
4. [Daftar 10 Lab Spesifik](#-daftar-10-lab-spesifik)
   - [Kategori 1: Kali Linux Tools Labs (5 Lab)](#kategori-1-kali-linux-tools-labs)
   - [Kategori 2: Manual Web Pentest & Bug Bounty (5 Lab)](#kategori-2-manual-web-pentest--bug-bounty)
5. [Panduan Instalasi & 1-Click Run](#-panduan-instalasi--1-click-run)
6. [Sistem Clue / Hint Progresif](#-sistem-clue--hint-progresif)
7. [Sistem Enkripsi & Keamanan Flag](#-sistem-enkripsi--keamanan-flag)
8. [Panduan Cheatsheet Tools Kali Linux](#-panduan-cheatsheet-tools-kali-linux)
9. [Roadmap Pengembangan & Promosi Kelas](#-roadmap-pengembangan--promosi-kelas)

---

## 🎯 Tentang KILAS_LAB

**KILAS_LAB** (*Kelas Interaktif Lab Analisis Siber*) adalah framework platform pembelajaran keamanan siber yang dirancang khusus untuk menjembatani teori dasar dengan skenario **Bug Bounty dunia nyata** dan kompetisi **LKS SMK Bidang Cyber Security**.

Berbeda dengan lab CTF konvensional yang menyajikan halaman statis kaku, setiap target di KILAS_LAB mensimulasikan sistem produksi web modern:
- 🛒 **E-Commerce Hardware & Toko Perhiasan Mewah**
- 💳 **FinTech Banking & Real-time Settlement Gateway**
- 🏢 **Enterprise HR & Staff Single Sign-On Portal**
- 🏥 **Hospital Clinical Electronic Health Records (EHR)**
- ✈️ **Logistics & Air Freight Cargo Operations**
- ☁️ **SaaS Cloud Storage, Webhook & PDF Automation**
- 💬 **Developer Community Forum dengan Bot Admin Otomatis**

Setiap lab memiliki sub-materi berjenjang (*Beginner &rarr; Intermediate &rarr; Advanced*) untuk membentuk pola pikir analisis yang tajam dan metodologis.

---

## ⚡ Fitur Unggulan

- **🚀 1-Click Runner (`python3 kilas.py`)**: Cukup satu perintah, platform CTF interaktif langsung aktif di browser (`http://127.0.0.1:5000`).
- **🎛️ Dynamic Lab Orchestration**: Tombol **Start Lab** dan **Stop Lab** langsung di antarmuka web memicu proses runner target pada port lokal independen.
- **💻 Dual Interface (Web & Interactive CLI)**: Mendukung mode grafis browser modern maupun mode terminal (`--cli`) bagi yang terbiasa bekerja di console Kali Linux.
- **💡 Progressive Hint/Clue System**: Clue metodologi dan petunjuk parameter terkunci secara default. Hanya dapat dibuka saat pembelajar menyerah atau butuh arahan, mencegah spoiler flag.
- **🔐 One-Way Salted Cryptographic Flag Storage**: Flag disimpan menggunakan hash kriptografis `SHA-256 + Salt` dengan constant-time comparison, mencegah dekripsi atau pencarian teks plaintext di repositori.
- **🎨 Modern Dark Slate Dashboard**: Tampilan clean dengan micro-interactions, elevated card hover, dan tanpa neon berlebih.
- **📦 Zero Heavy Dependencies**: Berjalan murni di Python 3, Flask, dan SQLite tanpa memerlukan Docker engine, siap dijalankan instan begitu di-clone.

---

## 🏗️ Arsitektur Sistem & Alokasi Port

```
[ KILAS_LAB Framework ]
       │
       ├── kilas.py (Runner & Process Manager)
       ├── data/kilas_platform.db (Central Platform Solves & Clues)
       │
       ├── [PORT 5000] CTF Web Dashboard Portal (http://127.0.0.1:5000)
       │
       ├── [PORT 8001] Lab 01: Nexus Tech Store (SQL Injection via Filter/Sort)
       ├── [PORT 8002] Lab 02: FinTech Horizon (Endpoint & Backup Fuzzing)
       ├── [PORT 8003] Lab 03: Corporate Pulse HR (Staff Auth Brute-Force)
       ├── [PORT 8004] Lab 04: Medix Health Record (Nikto Audit & Path Traversal)
       ├── [PORT 8005] Lab 05: AeroLogix Cargo (Service Enum & Header Bypass)
       ├── [PORT 8006] Lab 06: SecureCloud Drive (IDOR Invoice Extraction)
       ├── [PORT 8007] Lab 07: LuxeVault Boutique (Business Logic Price Tampering)
       ├── [PORT 8008] Lab 08: PDF Forge Hub (SSRF Localhost Filter Bypass)
       ├── [PORT 8009] Lab 09: OmniAuth SSO (JWT 'none' Algorithm Forgery)
       ├── [PORT 8010] Lab 10: DevConnect Forum (Stored XSS & Admin Bot Simulation)
       ├── [PORT 8011] Lab 11: MailCraft Automation (Server-Side Template Injection)
       ├── [PORT 8012] Lab 12: DataMesh Telemetry (Insecure Python Deserialization)
       ├── [PORT 8013] Lab 13: NetGuard Console (OS Command Injection & Space Bypass)
       ├── [PORT 8014] Lab 14: ApexPay Wallet (Concurrency & Race Condition Voucher)
       └── [PORT 8015] Lab 15: CryptoVault Custody (CSRF State Change & Victim Bot)
```

---

## 📚 Daftar 15 Lab Spesifik

### Kategori 1: Kali Linux Tools Labs (5 Lab)

| No | Lab ID | Target Web | Tool Utama | Port | Poin | Tingkat | Fokus Materi |
|:--:|:---|:---|:---:|:---:|:---:|:---:|:---|
| 01 | `lab_01_sqlmap` | Nexus Tech Commerce | `sqlmap` | 8001 | 100 | Beginner-Med | Parameter Fuzzing, UNION Extraction, Database Schema Dump |
| 02 | `lab_02_ffuf` | FinTech Horizon Gateway | `ffuf` / `gobuster` | 8002 | 150 | Intermediate | Hidden Endpoints, Backup Leakage (`.json`), Custom Headers |
| 03 | `lab_03_hydra` | Corporate Pulse HR Portal | `hydra` | 8003 | 100 | Beginner-Med | Differential Response Analysis, User Enumeration, Credential Spraying |
| 04 | `lab_04_nikto` | Medix Health Record System | `nikto` / `nuclei` | 8004 | 120 | Intermediate | Web Server Misconfig, Missing Headers, Exposed `/debug`, Path Traversal |
| 05 | `lab_05_nmap` | AeroLogix Cargo Tracker | `nmap` | 8005 | 120 | Intermediate | Service Banner Grabbing, Hidden Swagger API Docs, Header Authorization |

### Kategori 2: Manual Web Pentest & Bug Bounty (10 Lab)

| No | Lab ID | Target Web | Teknik Eksploitasi | Port | Poin | Tingkat | Fokus Materi |
|:--:|:---|:---|:---:|:---:|:---:|:---:|:---|
| 06 | `lab_06_idor` | SecureCloud Vault & Invoicing | IDOR Tampering | 8006 | 150 | Beginner-Med | Broken Object Level Authorization, Sequential ID Fuzzing, CFO Invoice Leak |
| 07 | `lab_07_logic` | LuxeVault High-End Boutique | Business Logic Flaw | 8007 | 200 | Intermediate | Negative Quantity Manipulation, Price Tampering, Cart Balancing |
| 08 | `lab_08_ssrf` | WebHook & Cloud PDF Forge | SSRF Filter Bypass | 8008 | 200 | Inter-Hard | Localhost Blacklist Evasion (`127.0.0.1`, `0.0.0.0`), Internal Metadata IAM |
| 09 | `lab_09_jwt` | OmniAuth Single Sign-On | JWT Claim Forgery | 8009 | 180 | Intermediate | JWT Structure, Alg 'none' Attack, Role Claim Escalation (`executive_admin`) |
| 10 | `lab_10_xss` | DevConnect Tech Forum | Stored XSS + Bot | 8010 | 180 | Intermediate | WAF/Script Filter Bypass, Event Handlers HTML5, Virtual Admin Bot Stealing |
| 11 | `lab_11_ssti` | MailCraft Campaign Automation | Jinja2 SSTI | 8011 | 200 | Intermediate | Template Sandbox Escape, Python MRO Class Traversal, RCE & File Read |
| 12 | `lab_12_deser` | DataMesh Telemetry Gateway | Insecure Deserialization | 8012 | 220 | Inter-Hard | Base64 Pickle Objects, `__reduce__` Method Code Execution, Token Theft |
| 13 | `lab_13_cmdi` | NetGuard NOC Console | OS Command Injection | 8013 | 160 | Beginner-Med | Command Chaining, Space Blacklist Bypass using `${IFS}`, File Extraction |
| 14 | `lab_14_race` | ApexPay Wallet & Voucher | Concurrency / TOCTOU | 8014 | 200 | Intermediate | Race Condition Limit Overrun, Multi-thread Bursting, Parallel Claim |
| 15 | `lab_15_csrf` | CryptoVault Asset Custody | CSRF State Change | 8015 | 180 | Intermediate | Missing Anti-CSRF Token, Lax Cookie, Victim Bot Simulation, Key Theft |

---

## 🚀 Panduan Instalasi & 1-Click Run

### 1. Clone Repositori
```bash
git clone https://github.com/xdaamar/KILAS.git
cd KILAS
```

### 2. Pasang Dependensi Python (Cukup sekali)
```bash
pip install -r requirements.txt
```

### 3. Jalankan KILAS_LAB Framework
```bash
# Mode Web Platform CTF Dashboard (Direkomendasikan)
python3 kilas.py

# Atau gunakan shortcut
python3 run.py
```
Buka browser Anda di `http://127.0.0.1:5000` untuk mengakses Dashboard KILAS_LAB!

### 4. Mode Terminal Interaktif (Opsional)
Bagi pengguna yang lebih suka kontrol melalui baris perintah CLI:
```bash
python3 kilas.py --cli
```

---

## 💡 Sistem Clue / Hint Progresif

Di setiap halaman detail lab (`/lab/<lab_id>`), terdapat bagian **Petunjuk & Arahan Metodologi**:
- **Terkunci secara Default**: Mendorong pembelajar menguji intuisi pentest terlebih dahulu.
- **Konfirmasi Buka Petunjuk**: Menampilkan kotak dialog persetujuan untuk memastikan pengguna benar-benar membutuhkan bantuan.
- **Arahan Tanpa Spoiler Flag**: Memberikan panduan perintah tools, parameter yang dicurigai, dan trik bypass tanpa membocorkan isi flag.

---

## 🔐 Sistem Enkripsi & Keamanan Flag

1. **Auto-Setup Database**: Setiap lab menginisialisasi database SQLite lokalnya secara otomatis pada runtime pertama.
2. **Kriptografis Salted Hash**: Flag disimpan pada tabel platform dalam bentuk hash:
   $$\text{Hash} = \text{SHA256}(\text{SALT} + \text{FLAG})$$
3. **Pencegahan Timing Attack**: Validasi jawaban menggunakan `hmac.compare_digest` di layer backend platform.
4. **Anti-Bruteforce**: Format flag menggunakan token entropi tinggi: `KILAS{<teknik_deskriptif>_<hex_token>}`.

---

## 🛠️ Panduan Cheatsheet Tools Kali Linux

### 1. SQLMap (Lab 01)
```bash
# Deteksi injeksi pada parameter kategori produk
sqlmap -u "http://127.0.0.1:8001/api/products?category=Laptops" --batch --dbs

# Eksfiltrasi tabel flag rahasia
sqlmap -u "http://127.0.0.1:8001/api/products?category=Laptops" -D nexus -T flag_vault --dump
```

### 2. FFUF / Gobuster (Lab 02)
```bash
# Fuzzing endpoint tersembunyi
ffuf -u http://127.0.0.1:8002/FUZZ -w wordlists/endpoints.txt -mc 200,301,403

# Fuzzing file konfigurasi/backup
ffuf -u http://127.0.0.1:8002/FUZZ -w wordlists/endpoints.txt -e .json,.bak,.old -mc 200
```

### 3. Hydra (Lab 03)
```bash
# Brute-force form HTTP POST portal staf HR
hydra -l hr.director -P wordlists/passwords.txt 127.0.0.1 -s 8003 http-post-form \
  "/login:username=^USER^&password=^PASS^:Kata sandi keliru"
```

### 4. Nikto (Lab 04)
```bash
# Audit miskonfigurasi server dan file diagnostik
nikto -h http://127.0.0.1:8004
```

### 5. Nmap (Lab 05)
```bash
# Enumerasi servis web dan pengambilan banner
nmap -p 8005 -sV --script http-enum,http-headers 127.0.0.1
```

---

## 🎯 Panduan Persiapan LKS SMK & Bug Bounty

| Target Keterampilan | Relevansi di LKS SMK | Relevansi di Bug Bounty Platform (HackerOne/Bugcrowd) |
|:---|:---|:---|
| **Automated Scanning** | Menghemat waktu saat reconnaissance tahap awal | Menemukan low-hanging fruits dan exposed assets |
| **Logic Flaw & Tampering** | Nilai tinggi pada modul Web Application Penetration | Vulnerability dengan bayaran bounty terbesar (*Critical Impact*) |
| **Privilege Escalation (IDOR/JWT)** | Soal tipe exploit horizontal & vertical admin bypass | Akses data pelanggan lain (*PII Data Leakage*) |
| **SSRF** | Eksploitasi interaksi layanan internal / intranet | Eksfiltrasi instance metadata token di Cloud AWS/GCP |

---

## 📈 Roadmap Pengembangan & Promosi Kelas

- [x] Rilis Framework KILAS_LAB v1.0 dengan 1-Click Runner
- [x] Peluncuran CTF Web Dashboard & Status Manager
- [x] 5 Lab Tools Kali Linux (`sqlmap`, `ffuf`, `hydra`, `nikto`, `nmap`)
- [x] 5 Lab Manual Web Pentest (`IDOR`, `Business Logic`, `SSRF`, `JWT`, `Stored XSS`)
- [x] Sistem Verifikasi Kriptografis Flag & Audit Solves
- [ ] Penambahan Lab Lanjutan (SSTI, Prototype Pollution, Deserialization)
- [ ] Integrasi Video Edukasi & Materi Silabus Kelas KILAS

---

## 📄 Lisensi & Kontributor
Dikembangkan dengan ❤️ oleh **KILAS Cyber Security Team** untuk komunitas pentester Indonesia, siswa SMK, dan pegiat keamanan siber.
GitHub Repository: [https://github.com/xdaamar/KILAS.git](https://github.com/xdaamar/KILAS.git)
