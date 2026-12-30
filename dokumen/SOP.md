# SOP Pemanfaatan Big Data Cuaca Kabupaten Berau

| | |
|---|---|
| Unit | Diskominfo Kab. Berau, Bidang Persandian dan Statistik |
| Nomor / tanggal | ........ / ........ |
| Versi | 0.1 (draf, belum disahkan) |

## 1. Tujuan
Menyediakan informasi cuaca yang mudah dipahami masyarakat dan data statistik pendukung.

## 2. Ruang lingkup
Pengambilan, penyimpanan, pengolahan, penjaminan kualitas, analisis, penyajian, dan evaluasi prakiraan serta peringatan dini cuaca Kabupaten Berau, termasuk cuaca maritim Perairan Berau dan Perairan Maratua.

## 3. Dasar
- Peraturan Presiden Nomor 39 Tahun 2019 tentang Satu Data Indonesia
- Peraturan Bupati Berau Nomor 4 Tahun 2022 tentang Penyelenggaraan Satu Data Indonesia Kabupaten Berau
- Ketentuan penggunaan data terbuka BMKG

## 4. Karakteristik big data
| Aspek | Wujud | Catatan |
|---|---|---|
| Velocity | peringatan diperiksa tiap 30 menit, prakiraan diambil tiap jam | BMKG memperbarui prakiraan 2 kali sehari |
| Variety | JSON (prakiraan), XML/CAP (peringatan), teks dan koordinat | |
| Volume | 110 lokasi, riwayat bertambah terus | volume sedang; besaran riil dilaporkan dari log |
| Veracity | sumber resmi dan pemeriksaan mutu otomatis | |
| Value | anjuran bagi warga, ringkasan per kecamatan | |

Teknik perolehan: pengambilan otomatis melalui API/umpan resmi (pengambilan berkala), tanpa mengikis halaman web.

## 5. Peran
| Peran | Tanggung jawab |
|---|---|
| Penanggung jawab (Kepala Bidang) | mengesahkan SOP dan laporan |
| Pengelola data (Statistisi) | menjalankan pipeline, memeriksa mutu, menyusun laporan |
| Pengelola portal Satu Data | menayangkan setelah disetujui |

## 6. Prosedur
| No | Kegiatan | Pelaksana | Waktu | Keluaran |
|---|---|---|---|---|
| 1 | Ambil prakiraan 110 lokasi (jeda 1,2 detik, di bawah batas 60/menit) | otomatis | tiap jam | data mentah |
| 2 | Ambil peringatan dini, saring menurut kecamatan Berau | otomatis | tiap 30 menit | peringatan_dini.csv |
| 2a | Ambil cuaca maritim 2 perairan; bila satu gagal, data lama dipertahankan | otomatis | tiap jam | maritim_*.csv, mutu_maritim_log.csv |
| 3 | Periksa mutu; bila kelengkapan < 80%, data publik lama dipertahankan | otomatis | tiap pengambilan | mutu_log.csv |
| 4 | Simpan riwayat per waktu analisis BMKG | otomatis | tiap pengambilan | riwayat/ |
| 5 | Analisis | otomatis | harian | analisis_kecamatan.csv |
| 6 | Pantau kegagalan dan tampilan dashboard | pengelola data | tiap hari kerja | catatan insiden |
| 7 | Susun dan tanda tangani laporan evaluasi | pengelola data, Kabid | tiap bulan | laporan |

## 7. Penjaminan kualitas
| Dimensi | Aturan | Target |
|---|---|---|
| Kelengkapan | lokasi berhasil / 110 | ≥ 95% (batas tayang 80%) |
| Validitas | suhu 15–45 °C, kelembapan 0–100%, angin 0–150 km/jam, cuaca terisi | ≥ 99% |
| Keunikan | kombinasi lokasi dan waktu | 0 duplikat |
| Kemutakhiran | umur waktu analisis BMKG | ≤ 18 jam |
| Ketepatan isi | cek acak 5 lokasi terhadap laman BMKG | tiap bulan |

Data maritim: kedua perairan harus berhasil diambil; validitas tinggi gelombang 0–15 m dan angin 0–100 knot. Ambang label laut (Waspada: gelombang ≥ 1,25 m, hujan petir/lebat; Perhatian: gelombang ≥ 0,75 m, hembusan ≥ 15 knot, atau hujan) adalah usulan daerah yang perlu dikonsultasikan dengan BMKG.

## 8. Penanganan gangguan
Bila eksekusi gagal dua kali berturut-turut: baca log Actions, periksa status layanan BMKG, jalankan ulang, catat di laporan. Bila format sumber berubah: hentikan jadwal, perbaiki, uji, aktifkan kembali.

## 9. Etika dan keamanan
Data tidak memuat data pribadi. BMKG selalu dicantumkan. Label Aman/Perhatian/Waspada dinyatakan sebagai olahan daerah. Akses tulis repositori dibatasi pada pengelola.
