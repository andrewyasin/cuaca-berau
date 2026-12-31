"""Ambil prakiraan cuaca seluruh kampung/kelurahan Berau dari API terbuka BMKG."""
import csv, gzip, io, json, sys, time
from collections import Counter
from datetime import datetime, timedelta

from umum import ROOT, DATA, SUMBER, baca_csv, tulis_csv, sekarang, unduh, dengan_slot_aktif

URL = "https://www.bmkg.go.id/publik/cuaca/{}"
JEDA = 1.2          # detik; batas BMKG 60 permintaan/menit/IP
KOLOM = ["adm4", "desa_kelurahan", "kecamatan", "lat", "lon", "lokasi_peta", "waktu_wita",
         "analisis_utc", "cuaca", "suhu_c", "kelembapan_persen", "curah_hujan_mm",
         "angin_kmj", "arah_angin_dari", "tutupan_awan_persen", "jarak_pandang",
         "tingkat", "saran", "sumber", "diambil_wita"]


def tingkat_dan_saran(kode, suhu, angin, teks):
    """Sistem pakar berbasis aturan: ubah angka menjadi anjuran bahasa awam.
    Ambang ditetapkan tim penyusun, BUKAN klasifikasi resmi BMKG."""
    t = teks.lower()
    if kode in (17, 95, 96, 97, 99) or "petir" in t:
        return "Waspada", "Potensi hujan petir. Hindari area terbuka dan berteduh di tempat aman."
    if kode in (65, 67) or "lebat" in t:
        return "Waspada", "Potensi hujan lebat. Waspadai genangan dan jalan licin."
    if "hujan" in t:
        return "Perhatian", "Bawa payung atau jas hujan."
    if "kabut" in t or "asap" in t:
        return "Perhatian", "Jarak pandang dapat terbatas. Hati-hati berkendara."
    if angin >= 25:
        return "Perhatian", "Angin cukup kencang. Nelayan dan pengguna perahu agar berhati-hati."
    if suhu >= 33:
        return "Perhatian", "Cuaca panas. Perbanyak minum air."
    return "Aman", "Cuaca mendukung untuk beraktivitas."


def urai(payload, lok, diambil):
    lokasi = payload.get("lokasi") or payload["data"][0]["lokasi"]
    for tempat in (lokasi, payload["data"][0].get("lokasi") or lokasi):
        if tempat.get("adm4") != lok["adm4"]:
            raise ValueError("Kode wilayah berbeda dari permintaan")
    float(lokasi["lat"]), float(lokasi["lon"])
    hasil = []
    for hari in payload["data"][0]["cuaca"]:
        for c in hari:
            tingkat, saran = tingkat_dan_saran(int(c["weather"]), float(c["t"]),
                                               float(c["ws"]), c["weather_desc"])
            hasil.append({
                "adm4": lok["adm4"], "desa_kelurahan": lok["desa_kelurahan"],
                "kecamatan": lok["kecamatan"], "lat": lokasi.get("lat"),
                "lon": lokasi.get("lon"),
                "lokasi_peta": f"{lokasi.get('lat')},{lokasi.get('lon')}",
                "waktu_wita": c["local_datetime"], "analisis_utc": c["analysis_date"],
                "cuaca": c["weather_desc"], "suhu_c": c["t"], "kelembapan_persen": c["hu"],
                "curah_hujan_mm": c.get("tp", ""), "angin_kmj": c["ws"],
                "arah_angin_dari": c.get("wd", ""), "tutupan_awan_persen": c.get("tcc", ""),
                "jarak_pandang": c.get("vs_text", ""), "tingkat": tingkat, "saran": saran,
                "sumber": SUMBER, "diambil_wita": diambil})
    if not hasil:
        raise ValueError("Prakiraan kosong")
    return hasil


def slot_berlaku(baris, kini):
    """Satu baris per lokasi: slot 3-jaman yang sedang berlaku, tanpa memakai prakiraan mendatang."""
    batas = (kini - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
    pilih = {}
    for b in sorted(baris, key=lambda b: b["waktu_wita"]):
        if batas < b["waktu_wita"] <= kini.isoformat(sep=" "):
            pilih[b["adm4"]] = b
    return list(pilih.values())


def ringkas_kecamatan(baris):
    grup = {}
    for b in baris:
        grup.setdefault((b["kecamatan"], b["waktu_wita"]), []).append(b)
    urut = {"Aman": 0, "Perhatian": 1, "Waspada": 2}
    out = []
    for (kec, waktu), g in sorted(grup.items()):
        terparah = max(g, key=lambda b: urut[b["tingkat"]])
        frek = Counter(b["cuaca"] for b in g)
        dominan = sorted(k for k, v in frek.items() if v == max(frek.values()))
        saran = terparah["saran"]
        if terparah["tingkat"] != "Aman" and len({b["tingkat"] for b in g}) > 1:
            saran = f'Contoh di {terparah["desa_kelurahan"]} ({terparah["cuaca"]}). {saran}'
        out.append({
            "kecamatan": kec, "waktu_wita": waktu,
            "cuaca_dominan": " / ".join(dominan),
            "suhu_min": min(float(b["suhu_c"]) for b in g),
            "suhu_maks": max(float(b["suhu_c"]) for b in g),
            "kelembapan_rata": round(sum(float(b["kelembapan_persen"]) for b in g) / len(g)),
            "angin_maks_kmj": max(float(b["angin_kmj"]) for b in g),
            "tingkat": terparah["tingkat"], "saran": saran,
            "jumlah_lokasi": len(g),
            "lokasi_peta": f"{sum(float(b['lat']) for b in g)/len(g):.6f},{sum(float(b['lon']) for b in g)/len(g):.6f}",
            "sumber": SUMBER, "diambil_wita": g[0]["diambil_wita"]})
    return out


def simpan_riwayat(baris, folder):
    """Satu berkas .csv.gz per waktu analisis BMKG; hanya ditulis ulang bila ada baris baru."""
    per = {}
    for b in baris:
        per.setdefault(b["analisis_utc"].replace(":", ""), []).append(b)
    for kunci, baru in per.items():
        path = folder / f"{kunci}.csv.gz"
        lama = []
        if path.exists():
            with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
                lama = list(csv.DictReader(f))
        gabung = {(b["adm4"], b["waktu_wita"]): b for b in lama}
        n = len(gabung)
        for b in baru:
            gabung.setdefault((b["adm4"], b["waktu_wita"]), b)
        if len(gabung) == n:
            continue
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=KOLOM, lineterminator="\n")
        w.writeheader()
        w.writerows(gabung[k] for k in sorted(gabung))
        folder.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))


def mutu(baris, total, gagal, kini):
    def valid(b):
        return (15 <= float(b["suhu_c"]) <= 45 and 0 <= float(b["kelembapan_persen"]) <= 100
                and 0 <= float(b["angin_kmj"]) <= 150 and b["cuaca"] != "")
    kunci = [(b["adm4"], b["waktu_wita"]) for b in baris]
    analisis = max((b["analisis_utc"] for b in baris), default="")
    umur = ""
    if analisis:
        a = datetime.fromisoformat(analisis).replace(tzinfo=None) + timedelta(hours=8)
        umur = round((kini - a).total_seconds() / 3600, 1)
    return {
        "waktu_wita": kini.isoformat(sep=" "), "lokasi_target": total,
        "lokasi_berhasil": total - len(gagal),
        "kelengkapan_persen": round(100 * (total - len(gagal)) / total, 1),
        "jumlah_baris": len(baris),
        "validitas_persen": round(100 * sum(map(valid, baris)) / len(baris), 2) if baris else 0,
        "duplikat": len(kunci) - len(set(kunci)), "umur_analisis_jam": umur,
        "lokasi_gagal": ";".join(gagal)}


def jalankan(ambil=unduh, jeda=JEDA, keluar=DATA, riwayat=ROOT / "riwayat"):
    lokasi = baca_csv(ROOT / "config" / "lokasi.csv")
    kini = sekarang()
    baris, gagal = [], []
    for lok in lokasi:
        try:
            baris += urai(json.loads(ambil(URL.format(lok["adm4"]))), lok, kini.isoformat(sep=" "))
        except Exception as e:  # satu lokasi gagal tidak menghentikan lainnya
            gagal.append(lok["adm4"])
            print(f"GAGAL {lok['adm4']}: {e}", file=sys.stderr)
        time.sleep(jeda)

    log = baca_csv(keluar / "mutu_log.csv")
    m = mutu(baris, len(lokasi), gagal, kini)
    tulis_csv(keluar / "mutu_log.csv", log + [m], list(m))

    # Gerbang mutu: data lama dipertahankan bila hasil terlalu sedikit
    if m["kelengkapan_persen"] < 80:
        sys.exit(f"Kelengkapan {m['kelengkapan_persen']}% < 80%, data publik tidak diperbarui.")

    publik = dengan_slot_aktif(baris, keluar / "cuaca_prakiraan.csv", "adm4", kini)
    tulis_csv(keluar / "cuaca_prakiraan.csv", publik, KOLOM)
    tulis_csv(keluar / "cuaca_sekarang.csv", slot_berlaku(publik, kini), KOLOM)
    kec = ringkas_kecamatan(publik)
    tulis_csv(keluar / "cuaca_kecamatan.csv", kec, list(kec[0]))
    simpan_riwayat(baris, riwayat)
    print(m)


if __name__ == "__main__":
    jalankan()
