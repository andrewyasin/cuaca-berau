# Membuat dashboard di Google Data Studio

## A. Jembatan Google Sheets
1. Buat Spreadsheet "Cuaca Berau". File → Settings → Locale: **United States** (agar desimal tidak rusak), zona waktu GMT+08:00.
2. Buat 5 tab. Di sel A1 masing-masing (ganti andrewyasin):

| Tab | Rumus |
|---|---|
| sekarang | =IMPORTDATA("https://raw.githubusercontent.com/andrewyasin/cuaca-berau/main/docs/data/cuaca_prakiraan.csv") |
| kecamatan | =IMPORTDATA("https://raw.githubusercontent.com/andrewyasin/cuaca-berau/main/docs/data/cuaca_kecamatan.csv") |
| peringatan | =IMPORTDATA("https://raw.githubusercontent.com/andrewyasin/cuaca-berau/main/docs/data/peringatan_dini.csv") |
| mutu | =IMPORTDATA("https://raw.githubusercontent.com/andrewyasin/cuaca-berau/main/docs/data/mutu_log.csv") |

Tambahkan tab **maritim**:

`=IMPORTDATA("https://raw.githubusercontent.com/andrewyasin/cuaca-berau/main/docs/data/maritim_prakiraan.csv")`

Pengambilan ulang oleh IMPORTDATA dapat terlambat, jadi dashboard **bukan real-time**. Cantumkan tautan BMKG untuk peringatan terkini.

## B. Sumber data
Data Studio → Create → Data source → Google Sheets, satu per tab. Atur tipe: `lokasi_peta` = Geo → Latitude, Longitude; `waktu_wita` = Date & Time; angka = Number.

## C. Tema
| Peran | Warna |
|---|---|
| Judul, header | biru #005BAA |
| Aman | hijau #00853F |
| Netral, teks sekunder | abu #6B7280 |
| Latar | putih / #F3F7FB |
| Perhatian | kuning #E6A100 |
| Waspada | merah #C62828 |

Biru, hijau, putih, dan abu mengikuti logo BMKG; kode hex adalah pendekatan, cocokkan dengan berkas logo resmi. Kuning dan merah hanya untuk peringatan.

## D. Atur waktu sebelum membuat grafik

Tab sekarang memakai cuaca_prakiraan.csv karena cuaca_sekarang.csv hanya merekam kondisi saat proses dijalankan. Gunakan tanggal dan waktu WITA untuk waktu_wita, diambil_wita, mulai, berakhir dan diperiksa_wita. Pastikan tidak terbaca sebagai teks. Jika kolom waktu peringatan kosong, periksa kembali tipe saat peringatan pertama masuk.

Tambahkan kolom kalkulasi Berlaku di sumber sekarang dan maritim. Interval tiga jam mengikuti asumsi program. Pastikan jarak slot sesuai saat memeriksa data asli.

~~~
CASE
 WHEN waktu_wita <= CURRENT_DATETIME("Asia/Makassar")
 AND CURRENT_DATETIME("Asia/Makassar") < DATETIME_ADD(waktu_wita, INTERVAL 3 HOUR)
 THEN 1 ELSE 0
END
~~~

Gunakan filter Sertakan → Berlaku = 1 pada peta, tabel sekarang dan kartu laut saja. Jangan gunakan pada grafik prakiraan. Jika kosong, tulis “Prakiraan untuk jam ini belum tersedia.” Periksa lagi setelah pergantian slot karena hasil bisa tersimpan di cache.

Di peringatan buat Status tampil. Batas satu jam adalah usulan untuk pemeriksaan ulang, bukan masa berlaku resmi.

~~~
CASE
 WHEN status = "PERINGATAN" AND mulai <= CURRENT_DATETIME("Asia/Makassar")
 AND berakhir > CURRENT_DATETIME("Asia/Makassar") THEN "Peringatan BMKG"
 WHEN status = "TIDAK ADA" AND diperiksa_wita <= CURRENT_DATETIME("Asia/Makassar")
 AND DATETIME_ADD(diperiksa_wita, INTERVAL 1 HOUR) > CURRENT_DATETIME("Asia/Makassar")
 THEN "Tidak ditemukan saat diperiksa"
 ELSE "Cek pembaruan BMKG"
END
~~~

## E. Rakit laporan

1. Buka https://datastudio.google.com/ dan pilih Laporan kosong. Hubungkan Google Sheets → Cuaca Berau → sekarang. Ulangi Tambahkan data untuk empat tab lainnya. Gunakan baris pertama sebagai nama kolom.
2. Pilih tata letak responsif, satu kolom pada HP. Gunakan huruf 16 untuk isi, minimal 14 untuk catatan. Letakkan tiga logo resmi secara proporsional di atas judul. Jangan publikasikan sebelum logo tersedia.
3. Buat empat halaman berikut. Di setiap halaman tambahkan tabel satu baris berisi diambil_wita, urut terbaru dahulu. Pada Tentang Data gunakan waktu_wita dari mutu dengan label “Pemeriksaan terakhir”, serta diambil_wita dari sekarang untuk waktu pengambilan. Jangan mengganti waktu pengambilan dengan waktu prakiraan.
4. Tulis pada setiap halaman “Sumber data: BMKG • Diambil [waktu] WITA. Prakiraan tidak real-time. Aman, Perhatian, dan Waspada adalah usulan daerah, bukan klasifikasi resmi BMKG.” Ganti [waktu] dengan komponen data. Tautkan https://www.bmkg.go.id/ untuk informasi terkini.

### Cuaca Sekarang

Paling atas tampilkan Status tampil, judul, kecamatan_terdampak, mulai, berakhir dan diperiksa_wita. Biarkan peringatan terpisah dari filter wilayah. Di bawahnya kelompokkan kontrol kecamatan dan desa_kelurahan dengan Google Maps dan tabel. Gunakan lokasi_peta sebagai koordinat, tingkat sebagai dimensi warna, nama kampung sebagai keterangan titik. Tabel memuat Kampung/Kelurahan, cuaca, suhu_c (°C), tingkat dan saran. Aktifkan pembungkusan teks.

### Prakiraan 3 Hari

Gunakan kecamatan dengan pilihan tunggal. Grafik garis per waktu_wita hingga jam, MIN(suhu_min) dan MAX(suhu_maks) dalam °C. Tabel berurutan dari awal ke akhir memuat waktu, cuaca_dominan, tingkat dan saran. Tampilkan hanya slot yang belum berakhir dalam 72 jam ke depan. Saran mengikuti tingkat tertinggi di kecamatan.

### Cuaca Laut

Buat dua tabel satu baris sebagai kartu, masing-masing difilter berdasarkan kode P.Y.02 Berau dan P.Y.01 Maratua serta Berlaku = 1. Tampilkan waktu, cuaca, tinggi dan kategori gelombang, tingkat. Grafik garis memakai waktu_wita, seri perairan dan MAX(tinggi_gelombang_m) per slot. Tabel menampilkan waktu, perairan, angin_knot, angin_dari dan saran. Jangan menjumlahkan tinggi gelombang.

### Tentang Data

Aman berarti tidak ada ambang lokal yang terpicu, tanpa jaminan keselamatan. Perhatian berarti perlu persiapan tambahan. Waspada berarti periksa peringatan dan ikuti arahan resmi. Grafik mutu memakai waktu_wita dan dua garis kelengkapan_persen serta validitas_persen, skala 0–100. Gunakan angka biasa dengan akhiran %, bukan format yang mengalikan lagi dengan 100. Kelengkapan mengukur cakupan lokasi. Validitas mengukur rentang nilai, bukan akurasi prakiraan.

## F. Pemeriksaan

Bandingkan satu kampung dan dua perairan dengan CSV. Uji sebelum awal dan tepat akhir slot, peringatan kedaluwarsa, filter kosong dan layar HP. Jangan gunakan data uji pada laporan publik. Pastikan waktu terlihat dan status tetap terbaca tanpa warna. Simpan sebagai draf hingga hasil diperiksa.
