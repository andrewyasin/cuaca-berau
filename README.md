# Cuaca Berau

Prakiraan cuaca dan peringatan dini untuk 13 kecamatan (110 kampung/kelurahan) di Kabupaten Berau, dari data terbuka BMKG.

**Sumber data: BMKG.** Wajib dicantumkan di setiap tampilan. Daftar kode wilayah diturunkan dari `cahyadsn/wilayah` (lisensi MIT).

## Alur

API BMKG → GitHub Actions → CSV di `docs/data/` → Google Sheets → Data Studio

Portal Satu Data Berau tidak diubah. Penayangan di portal dilakukan kemudian oleh pengelola portal.

## Memasang

1. Buat repositori **publik** baru (mis. `cuaca-berau`), unggah seluruh isi folder, termasuk `.github`.
2. Pastikan Actions diizinkan. Izin contents: write sudah ditetapkan per workflow.
3. Tab Actions → jalankan **Perbarui cuaca** lalu **Perbarui peringatan** (Run workflow).
4. Opsional setelah pemeriksaan data dan logo, Settings → Pages → Branch `main`, folder `/docs`.
5. Unggah logo ke `docs/assets/`.
6. Lanjutkan ke `dokumen/Panduan-Data-Studio.md`.

## Isi data

| Berkas | Isi |
|---|---|
| cuaca_sekarang.csv | satu baris per kampung, slot berlaku saat diambil |
| cuaca_kecamatan.csv | ringkasan per kecamatan per 3 jam |
| cuaca_prakiraan.csv | seluruh prakiraan yang tersedia (±3 hari) |
| peringatan_dini.csv | peringatan yang menyebut kecamatan di Berau |
| analisis_kecamatan.csv | hasil analisis harian |
| maritim_sekarang.csv, maritim_prakiraan.csv | Perairan Berau (P.Y.02) dan Maratua (P.Y.01) |
| mutu_maritim_log.csv | mutu data maritim |
| mutu_log.csv | catatan penjaminan kualitas tiap eksekusi |

## Unsur Sains Data (profil lulusan UPN "Veteran" Jawa Timur)

| Profil | Wujud di proyek |
|---|---|
| Data Engineer | pipeline otomatis, arsip riwayat terkompresi, gerbang mutu |
| Data Analyst | dashboard, persentase slot hujan per kecamatan |
| Data Scientist | analisis seberapa sering prakiraan hujan direvisi |
| Machine Learning Engineer | pengelompokan kecamatan (K-Means), menunggu minimal 30 tanggal pengambilan |
| Intelligent System Developer | anjuran otomatis berbasis aturan (sistem pakar sederhana) |
| Akademisi | metode, kamus data, dan SOP terdokumentasi |

## Batasan

- Ini prakiraan, bukan hasil pengamatan atau sensor.
- Jadwal GitHub Actions bisa terlambat. Untuk keadaan darurat rujuk kanal resmi BMKG dan BPBD.
- Jadwal di repositori publik dapat dinonaktifkan GitHub bila 60 hari tanpa aktivitas.

## Uji

Gunakan Python 3.12 dan jalankan python -m pip install -r requirements.txt terlebih dahulu. Contoh Gambir dan Teluk Jakarta hanya dipakai dalam direktori sementara.

`python tests/uji.py` (tanpa internet, memakai contoh respons resmi BMKG).
