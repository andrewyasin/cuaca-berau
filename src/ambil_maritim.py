"""Ambil prakiraan cuaca maritim perairan Berau dan Maratua dari BMKG."""
import json, sys, time
from datetime import timedelta

from umum import DATA, SUMBER, baca_csv, tulis_csv, sekarang, unduh, dengan_slot_aktif

URL = "https://www.bmkg.go.id/publik/maritim/{}"
PERAIRAN = {"P.Y.02": "Perairan Berau", "P.Y.01": "Perairan Maratua"}
KOLOM = ["kode", "perairan", "waktu_wita", "diterbitkan_utc", "cuaca", "suhu_c",
         "kelembapan_persen", "angin_dari", "angin_knot", "hembusan_knot",
         "kategori_gelombang", "tinggi_gelombang_m", "arus_ke", "arus_knot",
         "tingkat", "saran", "sumber", "diambil_wita"]


def tingkat_dan_saran(gelombang, hembusan, cuaca):
    """Ambang olahan daerah, BUKAN klasifikasi resmi BMKG. Sahkan bersama BMKG."""
    if gelombang >= 1.25 or "petir" in cuaca.lower() or "lebat" in cuaca.lower():
        return "Waspada", "Perahu kecil sebaiknya menunda berlayar. Cek informasi resmi BMKG."
    if gelombang >= 0.75 or hembusan >= 15 or "hujan" in cuaca.lower():
        return "Perhatian", "Berhati-hati, gunakan pelampung, dan pantau perubahan cuaca."
    return "Aman", "Kondisi relatif tenang. Tetap gunakan pelampung."


def urai(d, kode, diambil):
    if d.get("code") != kode or not d["forecast"]:
        raise ValueError("Kode perairan tidak sesuai atau prakiraan kosong")
    hasil = []
    for f in d["forecast"]:
        tingkat, saran = tingkat_dan_saran(float(f["wave_height"]), float(f["wind_gust"]), f["weather"])
        hasil.append({
            "kode": kode, "perairan": PERAIRAN[kode],
            "waktu_wita": f["local_datetime"].replace("T", " "), "diterbitkan_utc": d["issued"],
            "cuaca": f["weather"], "suhu_c": f["temp_avg"], "kelembapan_persen": f["rh_avg"],
            "angin_dari": f["wind_from"], "angin_knot": f["wind_speed"],
            "hembusan_knot": f["wind_gust"], "kategori_gelombang": f["wave_cat"],
            "tinggi_gelombang_m": f["wave_height"], "arus_ke": f["current_to"],
            "arus_knot": f["current_speed"], "tingkat": tingkat, "saran": saran,
            "sumber": SUMBER, "diambil_wita": diambil})
    return hasil


def jalankan(ambil=unduh, jeda=1.2, keluar=DATA):
    kini = sekarang()
    baris, gagal = [], []
    for kode in PERAIRAN:
        try:
            baris += urai(json.loads(ambil(URL.format(kode))), kode, kini.isoformat(sep=" "))
        except Exception as e:
            gagal.append(kode)
            print(f"GAGAL {kode}: {e}", file=sys.stderr)
        time.sleep(jeda)

    valid = sum(0 <= float(b["tinggi_gelombang_m"]) <= 15 and 0 <= float(b["angin_knot"]) <= 100 for b in baris)
    m = {"waktu_wita": kini.isoformat(sep=" "),
         "kelengkapan_persen": round(100 * (len(PERAIRAN) - len(gagal)) / len(PERAIRAN), 1),
         "jumlah_baris": len(baris),
         "validitas_persen": round(100 * valid / len(baris), 2) if baris else 0,
         "perairan_gagal": ";".join(gagal)}
    log = baca_csv(keluar / "mutu_maritim_log.csv")
    tulis_csv(keluar / "mutu_maritim_log.csv", log + [m], list(m))
    if gagal:  # data lama dipertahankan
        sys.exit("Data maritim tidak lengkap, data publik tidak diperbarui.")

    # arsip: satu berkas per waktu terbit
    for kunci in {b["diterbitkan_utc"] for b in baris}:
        nama = kunci.replace(" UTC", "").replace(":", "").replace(" ", "T")
        lama = baca_csv(keluar / "riwayat_maritim" / f"{nama}.csv")
        gabung = {(b["kode"], b["waktu_wita"]): b for b in lama}
        for b in baris:
            if b["diterbitkan_utc"] == kunci:
                gabung.setdefault((b["kode"], b["waktu_wita"]), b)
        if len(gabung) > len(lama):
            tulis_csv(keluar / "riwayat_maritim" / f"{nama}.csv", [gabung[k] for k in sorted(gabung)], KOLOM)

    publik = dengan_slot_aktif(baris, keluar / "maritim_prakiraan.csv", "kode", kini)
    tulis_csv(keluar / "maritim_prakiraan.csv", publik, KOLOM)
    batas = (kini - timedelta(hours=3)).isoformat(sep=" ")
    sekarang_ = {}
    for b in sorted(publik, key=lambda b: b["waktu_wita"]):
        if batas < b["waktu_wita"] <= kini.isoformat(sep=" "):
            sekarang_.setdefault(b["kode"], b)
    tulis_csv(keluar / "maritim_sekarang.csv", list(sekarang_.values()), KOLOM)
    print(m)


if __name__ == "__main__":
    jalankan()
