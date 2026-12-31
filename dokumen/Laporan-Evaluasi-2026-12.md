# Evaluasi Cuaca Berau — 2026-12

Disusun otomatis 31-12-2026 10:02 WITA. Sumber data: BMKG.

- Hari dengan data: 2
- Jumlah eksekusi tercatat: 5
- Total baris diproses (termasuk pengambilan berulang): 10,230

## Penjaminan kualitas

| Indikator | Target | Capaian | Status |
|---|---|---|---|
| Keberhasilan eksekusi (lolos gerbang mutu) | ≥ 95% | 100.00 | Tercapai |
| Kelengkapan lokasi rata-rata | ≥ 95% | 100.00 | Tercapai |
| Validitas nilai rata-rata | ≥ 99% | 100.00 | Tercapai |
| Umur analisis BMKG rata-rata (jam) | ≤ 18 | 4.90 | Tercapai |
| Jumlah duplikat | 0 | 0.00 | Tercapai |

## Cuaca maritim

- Eksekusi tercatat: 5
- Eksekusi lengkap (2 perairan): 100.00%
- Validitas rata-rata: 100.00%

## Cuaca Berau | Uji coba awal Desember 2026

Pemeriksaan 30 Desember 2026 WITA. Sumber data: BMKG. Prakiraan tidak real-time.

Tujuan uji adalah memeriksa lokasi dan waktu prakiraan untuk warga. SOP masih berupa draf. Belum ada kesimpulan pemenuhan EPSS atau bukti pemakaian masyarakat.

| Pemeriksaan | Hasil dan batas bukti |
|---|---|
| Wilayah | 110 kode unik pada 13 kecamatan dalam konfigurasi. Ini target, bukan jumlah lokasi berhasil. |
| Respons asli melalui browser | Merabu, Kelay (64.03.01.2001), Perairan Maratua (P.Y.01) dan Perairan Berau (P.Y.02) cocok dengan identitas BMKG. Hasil pengambilan otomatis dicatat terpisah di bawah. |
| Uji lokal | Simulasi terpisah dari data publik. Kode berbeda ditolak. Slot tepat tiga jam lalu dan slot mendatang dikeluarkan. |
| Mutu produksi | Gunakan hanya log riil. Kelengkapan menghitung lokasi berhasil terhadap target. Validitas menguji rentang nilai, bukan ketepatan ramalan. Pengambilan berulang bukan observasi unik. |
| Peringatan | Pencocokan nama kecamatan dapat melewatkan variasi nama. Periksa terhadap CAP resmi sebelum dipublikasikan. |

### Verifikasi operasional pertama

Pada 30 Desember 2026, pengelola menguji alur BMKG ke GitHub untuk menyiapkan informasi cuaca warga. [Eksekusi cuaca dan laut](https://github.com/andrewyasin/cuaca-berau/actions/runs/52699860805) berhasil. Mulai pukul 15.04.56 WITA, seluruh 110 kode wilayah mengembalikan 2.090 baris. Ringkasan memuat 247 baris untuk 13 kecamatan dan 19 waktu. Dua perairan menghasilkan 22 baris pada 15.07.48 WITA. Tidak ada duplikat pasangan kode darat dan waktu. Nilai yang diuji lolos pemeriksaan rentang, tanpa pembandingan dengan pengamatan lapangan.

[Pemeriksaan peringatan](https://github.com/andrewyasin/cuaca-berau/actions/runs/52699889063) pada 15.08.05 WITA tidak menemukan kecamatan yang cocok. Ini hasil pencarian pada satu waktu, bukan jaminan keselamatan.

**Kendala dan tindakan.** Pada pengambilan pertama, prakiraan darat dimulai 16.00 dan laut 17.00 WITA. Tampilan sekarang harus kosong sampai waktu tersebut. Untuk pengambilan berikutnya pertahankan slot lama hanya selama masih berlaku dan belum diganti. Pantau jeda impor Sheets dan riwayat kegagalan Actions. Hasil satu hari belum mewakili kinerja satu bulan. Belum tersedia bukti pelatihan model, evaluasi dampak publik atau pengesahan.

### Verifikasi kedua dan dashboard pada 30 Desember 2026

[Pengambilan kedua](https://github.com/andrewyasin/cuaca-berau/actions/runs/52763681120) mulai 21.51.29 WITA mencatat 110 dari 110 lokasi dan 1.870 baris prakiraan darat. Kedua pengambilan mencakup kedua perairan. [Pemeriksaan peringatan](https://github.com/andrewyasin/cuaca-berau/actions/runs/52763655328) pada 21.51.13 WITA tidak menemukan kecocokan untuk Berau. Hasil tersebut hanya berlaku saat pemeriksaan.

Google Sheets sempat menampilkan satu baris mutu setelah pengambilan kedua. Setelah penyegaran manual URL impor, dua waktu pengambilan muncul di Sheets dan grafik mutu. Data Studio menampilkan 110 lokasi, dua kartu prakiraan laut dan waktu pemeriksaan peringatan. Contoh Merabu masih memakai prakiraan pukul 19.00 dari pengambilan pertama selama slot tersebut berlaku. Waktu pengambilan dipertahankan sesuai sumber.

Pada 30 Desember, dua pengambilan awal dipicu manual. Keandalan jadwal otomatis, jeda penyegaran tanpa intervensi, tampilan pada HP fisik dan pemakaian oleh masyarakat belum terverifikasi. Sebelum rilis, cocokkan waktu di CSV, Sheets dan dashboard saat pergantian slot WITA. Periksa kembali jika ada data lama yang masih tampil. Logo resmi masih menunggu berkas.

### Verifikasi lanjutan 31 Desember 2026 WITA

Sumber data: BMKG. Rekap [evaluasi pukul 10.02](https://github.com/andrewyasin/cuaca-berau/actions/runs/52883218570) mencakup lima eksekusi selama dua hari. Sebanyak 10.230 baris mencakup pengambilan berulang. Kelengkapan lokasi dan validitas rentang rata-rata masing-masing 100%, tanpa duplikat yang terdeteksi dalam pemeriksaan. Ketepatan prakiraan terhadap pengamatan lapangan belum diukur.

- Dua pengambilan terjadwal berhasil pada [30 Desember pukul 23.17](https://github.com/andrewyasin/cuaca-berau/actions/runs/52778947282) dan [31 Desember pukul 06.12](https://github.com/andrewyasin/cuaca-berau/actions/runs/52850633955). Jeda 6 jam 55 menit melampaui target satu jam. [Peringatan pertama](https://github.com/andrewyasin/cuaca-berau/actions/runs/52780984443) dan [berikutnya](https://github.com/andrewyasin/cuaca-berau/actions/runs/52845139404) juga berjalan terjadwal. Penyegaran otomatis hingga layar saat Sheets ditutup belum terbukti.
- Pukul 07.00 ada 110 lokasi unik. Filter menampilkan Segah 13, Tanjung Redeb 6, Sambaliung 14, Kelay 14, Pulau Derawan 5, Maratua 4 dan Biduk-Biduk 6. Navigasi empat halaman dan reset berfungsi.
- Sesudah [pengambilan manual](https://github.com/andrewyasin/cuaca-berau/actions/runs/52882658673), pada pukul 10.00 hanya 61 lokasi di 9 kecamatan memiliki prakiraan berlaku. Sebanyak 49 lainnya baru mulai pukul 11.00. Rata-rata 28,82 °C, kelembapan 75,49% dan angin 6,73 km/jam hanya mewakili 61 lokasi, masing-masing berbobot sama. Halaman utama menampilkan cakupan waktu tersebut. [Pemeriksaan peringatan](https://github.com/andrewyasin/cuaca-berau/actions/runs/52882682606) dilakukan terpisah.
- Saat dua waktu masih berlaku, gunakan waktu terbaru per kode lokasi. Di Segah pada 30 Desember pukul 19.00, 9 dari 13 lokasi cerah dan Punan Segah hujan ringan. Saran mempertimbangkan risiko tertinggi meskipun kondisi dominan berbeda.

### Tindak lanjut yang diusulkan hingga 31 Desember 2026

Pengelola data memeriksa log cuaca, dua perairan dan peringatan, mencatat ID eksekusi, serta menelusuri setiap lokasi gagal. Pengelola dashboard membandingkan sampel CSV dengan tampilan HP, termasuk saat data kedaluwarsa. Penanggung jawab meninjau ambang dan SOP. Catat tanggal aktual dan bukti saat tersedia.

### Kontribusi sains data

Data Engineer menyiapkan pengambilan, arsip dan log. Data Analyst merangkum prakiraan per kecamatan. Data Scientist menilai perubahan prediksi hujan untuk waktu yang sama jika ada beberapa terbitan. Intelligent System Developer merancang saran berbasis aturan daerah. Machine Learning Engineer menyiapkan K-Means setelah minimal 30 hari pengambilan, tanpa klaim model telah dilatih. Akademisi mendokumentasikan metode, keterbatasan dan pengujian. Peran ini menjelaskan fungsi, bukan jumlah petugas.

Pengambilan API berkala saja belum membuktikan skala big data. Aman, Perhatian, dan Waspada merupakan usulan daerah, bukan klasifikasi resmi BMKG.

Referensi pemeriksaan: https://www.bmkg.go.id/publik/cuaca/64.03.01.2001 · https://www.bmkg.go.id/publik/maritim/P.Y.01 · https://www.bmkg.go.id/publik/maritim/P.Y.02


## Pengesahan

Draf uji coba, belum disahkan. Nama pemeriksa dan tanggal diisi saat penelaahan resmi.
