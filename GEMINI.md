# KILAS & AGY Framework Protocol: Free Tier & Token-Optimal Execution Rule

## 1. Task Intake & Workload Estimation Protocol
Setiap kali USER memberikan sebuah task, AGENT WAJIB melakukan estimasi beban kerja di awal respons dengan format ringkas:
```
📊 [ESTIMASI BEBAN KERJA]
- Estimasi Turns: X turn
- Estimasi Token Budget: ~Y token
- Klasifikasi Eksekusi: [AMBAK: 1x Run] ATAU [MULTI-STAGE: Checkpointed (N Bagian)]
```

### Aturan Klasifikasi Eksekusi:
- **Jika [AMBAK: 1x Run]** (Task ringan hingga sedang, < 5 turns, aman dari batas RPM/TPM):
  -> LANGSUNG selesaikan secara utuh dalam 1x rangkaian eksekusi tanpa menunda.
- **Jika [MULTI-STAGE: Checkpointed]** (Task besar, > 5 turns, instalasi masif, atau banyak modul):
  -> Pecah menjadi bagian-bagian logis mandiri (Part 1, Part 2, dst.).
  -> Kerjakan Part 1 sampai selesai, lakukan commit/save checkpoint ke disk/Git.
  -> Berikan instruksi jelas kepada user untuk melanjutkan Part berikutnya saat kuota/turn siap.

## 2. Token Efficiency & Clean Architecture Principles
- **Batching Tool Calls**: Wajib menggabungkan search, read, write, dan bash command secara paralel dalam turn yang sama (Zero 1-tool-per-turn).
- **High Code Density**: Gunakan First-Principles & Clean Code (KISS & YAGNI). Hindari boilerplate kelas berlapis yang tidak perlu.
- **Concise & High-Impact Output**: Hindari basa-basi generic AI. Berikan rekap yang padat, teknis, dan langsung pada substansi.
- **State Checkpointing**: Selalu simpan state pekerjaan penting ke file atau git commit di setiap milestone.

## 3. Quota & Reset Awareness
- **RPM/TPM Window**: Reset setiap 60 detik (sliding window). Jika menemui 429, jeda sejenak tanpa panik.
- **Daily Quota (RPD)**: Reset setiap pukul 00:00 UTC (07:00 WIB). Kuota Flash harian 1.500 RPD.
