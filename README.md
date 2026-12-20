# BriefCheck

Tempel teks brief hackathon, dapatkan kartu gate sebelum memutuskan gas:
entry fee, online/offline, solo/tim, batas negara/peserta, AI allowed/dilarang,
deadline terdeteksi, syarat demo/video/repo, hadiah cash vs kredit, skor
kesiapan 0–100, daftar pertanyaan belum terjawab, dan rencana build 7 hari.
Dibuat untuk builder phone-only yang menilai banyak hackathon dalam waktu sempit.

Analisisnya deterministik (regex, bahasa Inggris + Indonesia) — tanpa LLM,
tanpa akun, tanpa API key, tanpa dependensi di luar Python stdlib.

## Cara jalan (satu perintah)

```bash
cd fireworks-ultra-fast
python3 app.py
# buka http://127.0.0.1:8765
```

Klik "Pakai contoh Fireworks" untuk contoh brief bawaan, atau tempel brief
sendiri lalu "Cek gate brief ini". Hasil bisa disalin dengan tombol "Salin hasil".

Endpoint: `POST /api/analyze` dengan JSON `{"text": "..."}`.

## Tests (offline)

```bash
python3 tests/run_tests.py   # 4/4, tanpa pytest
```

Mencakup brief lolos, brief berbayar/student-only/AI-dilarang/offline/kredit,
dan brief kosong/ambigu.

## Adapter Fireworks opsional (bukan syarat jalan)

`briefcheck.fireworks_enrich(text)` memanggil Fireworks API
(OpenAI-compatible, `https://api.fireworks.ai/inference/v1/chat/completions`)
hanya bila env `FIREWORKS_API_KEY` terisi. Tanpa key, aplikasi tetap jalan penuh.

**Jujur soal bukti Nexus:** API call seperti itu BUKAN bukti penggunaan Nexus
untuk Fireworks Ultra-fast Buildathon. Bukti yang diminta rules resmi adalah
proses build dengan coding agent yang terhubung ke Fireworks Nexus
(mis. `nexus codex` / `nexus claude`, model Nexus Auto atau open-weight-only)
+ screenshot dashboard Nexus teredaksi dari akun terdaftar tiap builder +
penjelasan bagaimana aktivitas Nexus berkontribusi ke proyek. Prototipe ini
dibangun lokal tanpa akun; ia baru menjadi entry yang sah bila dibangun/
dilanjutkan ulang secara bermakna lewat Nexus selama build window. Lihat
RESEARCH.md dan ZULFAN-STEPS.md.

## Demo script 60 detik (video HackerSquad)

1. (0–10 dtk) Masalah: "Saya builder phone-only. Brief hackathon menyembunyikan
   gate — entry fee, student-only, AI dilarang, hadiah kredit — yang membuang
   seminggu build."
2. (10–25 dtk) Tempel brief contoh Fireworks, klik cek: tunjukkan stamp
   verdict, skor, dan delapan gate.
3. (25–40 dtk) Tempel brief buruk (berbayar, offline, AI dilarang): verdict
   berubah jadi JANGAN GAS DULU; tunjukkan pertanyaan belum terjawab.
4. (40–55 dtk) Walkthrough Nexus: tunjukkan coding agent terhubung Nexus yang
   membangun/menguji fitur ini (sesuai proses build nyata saat itu).
5. (55–60 dtk) "My favorite feature about Fireworks Nexus is …" + satu contoh
   konkret dari build. (Durasi/bahasa/caption final menunggu rules pending.)

## Batasan

- Regex deterministik: brief yang menulis gate dengan kata tak lazim bisa
  terbaca "unknown" — itu disengaja; unknown menjadi pertanyaan, bukan tebakan.
- Skor adalah alat triase, bukan penilaian peluang menang atau eligibility.
  Eligibility negara/payout hanya sah dari rules resmi final.
- Deadline terdeteksi dari pola tanggal Inggris; selalu konfirmasi UTC/WIB manual.
