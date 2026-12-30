"""Ambil peringatan dini cuaca (nowcast CAP) BMKG yang menyebut kecamatan di Berau."""
from datetime import datetime
from umum import WITA
import xml.etree.ElementTree as ET

from umum import ROOT, DATA, SUMBER, baca_csv, tulis_csv, sekarang, unduh

FEED = "https://www.bmkg.go.id/alerts/nowcast/id"
NS = {"c": "urn:oasis:names:tc:emergency:cap:1.2"}
KOLOM = ["status", "judul", "kejadian", "kecamatan_terdampak", "tingkat_keparahan",
         "mulai", "berakhir", "uraian", "infografis", "tautan", "sumber", "diperiksa_wita"]


def kecamatan_disebut(teks, daftar):
    import re
    return [k for k in daftar if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", teks, re.I)]


def jalankan(ambil=unduh, keluar=DATA):
    daftar = sorted({b["kecamatan"] for b in baca_csv(ROOT / "config" / "lokasi.csv")})
    kini = sekarang().isoformat(sep=" ")
    hasil = []
    feed = ET.fromstring(ambil(FEED))
    if feed.find("channel") is None:
        raise ValueError("Format RSS tidak dikenali")
    for item in feed.iter("item"):
        if "Kalimantan Timur" not in (item.findtext("title") or ""):
            continue
        tautan = item.findtext("link").strip()
        info = ET.fromstring(ambil(tautan)).find("c:info", NS)
        g = lambda tag: (info.findtext(f"c:{tag}", "", NS) or "").strip()
        kena = kecamatan_disebut(g("description"), daftar)
        if kena:
            def lokal(tag):
                dt = datetime.fromisoformat(g(tag))
                if not dt.tzinfo:
                    raise ValueError("CAP tanpa zona waktu")
                return dt.astimezone(WITA).replace(tzinfo=None).isoformat(sep=" ")
            mulai, akhir = lokal("onset" if g("onset") else "effective"), lokal("expires")
            if akhir <= kini:
                continue
            hasil.append({
                "status": "PERINGATAN", "judul": g("headline"), "kejadian": g("event"),
                "kecamatan_terdampak": ", ".join(kena), "tingkat_keparahan": g("severity"),
                "mulai": mulai, "berakhir": akhir,
                "uraian": " ".join(g("description").split()), "infografis": g("web"),
                "tautan": tautan, "sumber": SUMBER, "diperiksa_wita": kini})
    if not hasil:  # baris penanda agar Data Studio tidak kosong/error
        hasil = [{"status": "TIDAK ADA", "judul": "Peringatan untuk Berau tidak ditemukan saat diperiksa",
                  "sumber": SUMBER, "diperiksa_wita": kini}]
    tulis_csv(keluar / "peringatan_dini.csv", hasil, KOLOM)
    print(hasil[0]["status"], len(hasil))


if __name__ == "__main__":
    jalankan()
