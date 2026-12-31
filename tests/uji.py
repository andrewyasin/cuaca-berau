import sys, tempfile, json
from pathlib import Path
AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "src"))
import ambil_cuaca as c, ambil_peringatan as p, analisis
from umum import baca_csv

tmp = Path(tempfile.mkdtemp())
contoh = (AKAR / "tests/contoh/prakiraan.json").read_bytes()
# Simulasi kode untuk uji alur saja. Seluruh keluaran tetap di folder sementara.
def simulasi(u):
    d = json.loads(contoh)
    d["lokasi"]["adm4"] = d["data"][0]["lokasi"]["adm4"] = u.split("/")[-1]
    return json.dumps(d)
c.jalankan(ambil=simulasi, jeda=0, keluar=tmp, riwayat=tmp / "r")
pra = baca_csv(tmp / "cuaca_prakiraan.csv")
assert pra and len({b["adm4"] for b in pra}) == 110
assert len({b["kecamatan"] for b in baca_csv(tmp / "cuaca_kecamatan.csv")}) == 13
assert baca_csv(tmp / "mutu_log.csv")[0]["duplikat"] == "0"
analisis.jalankan(riwayat=tmp / "r", keluar=tmp)
assert len(baca_csv(tmp / "analisis_kecamatan.csv")) == 13
assert c.tingkat_dan_saran(95, 27, 5, "Hujan Petir")[0] == "Waspada"
assert p.kecamatan_disebut("di Tanjung Redeb, Segah.", ["Segah", "Tanjung Redeb", "Kelay"]) == ["Segah", "Tanjung Redeb"]

# peringatan: umpan buatan untuk uji saja
ns = "urn:oasis:names:tc:emergency:cap:1.2"
feed = b"<rss><channel><item><title>Hujan di Kalimantan Timur</title><link>x</link></item></channel></rss>"
from datetime import timedelta
awal = p.sekarang().replace(tzinfo=p.WITA)
cap = f"<alert xmlns='{ns}'><info><effective>{awal.isoformat()}</effective><expires>{(awal+timedelta(hours=1)).isoformat()}</expires><headline>Uji</headline><description>khususnya di Maratua, Kelay.</description></info></alert>".encode()
p.jalankan(ambil=lambda u: cap if u == "x" else feed, keluar=tmp)
assert baca_csv(tmp / "peringatan_dini.csv")[0]["kecamatan_terdampak"] == "Kelay, Maratua"
import ambil_maritim as m
laut = (AKAR / "tests/contoh/maritim.json").read_bytes()
m.jalankan(ambil=lambda u: json.dumps(dict(json.loads(laut), code=u.split("/")[-1])), jeda=0, keluar=tmp)
assert {b["kode"] for b in baca_csv(tmp / "maritim_prakiraan.csv")} == {"P.Y.01", "P.Y.02"}
assert m.tingkat_dan_saran(1.5, 5, "Berawan")[0] == "Waspada"
assert m.tingkat_dan_saran(0.3, 5, "Cerah")[0] == "Aman"
import laporan_evaluasi as l
l.DATA, l.ROOT = tmp, tmp; (tmp / "dokumen").mkdir()
bln = baca_csv(tmp / "mutu_log.csv")[0]["waktu_wita"][:7]
l.jalankan(bln)
assert "Cuaca maritim" in (tmp / "dokumen" / f"Laporan-Evaluasi-{bln}.md").read_text()
from datetime import datetime
now = datetime(2026,12,30,12)
rows = [dict(adm4=str(h), waktu_wita=f"2026-12-30 {h:02d}:00:00") for h in (9,10,12,13)]
assert c.slot_berlaku(rows, now) == rows[1:3]
for fn, data, key in [(c.urai, contoh, {"adm4":"64.03.01.2001"}), (m.urai, laut, "P.Y.01")]:
    try:
        fn(json.loads(data),key,"")
    except ValueError:
        continue
    raise AssertionError("Kode berbeda diterima")
from umum import dengan_slot_aktif, tulis_csv
tulis_csv(tmp / "lama.csv", rows, ["adm4", "waktu_wita"])
baru = [dict(adm4=str(h), waktu_wita="2026-12-30 15:00:00") for h in (9,10,12)]
assert len(dengan_slot_aktif(baru, tmp / "lama.csv", "adm4", now)) == 5
tumpang = [dict(b, adm4="X") for b in rows]
assert c.slot_berlaku(tumpang[::-1], now) == [tumpang[2]]
sampel = baca_csv(tmp / "cuaca_prakiraan.csv")[0]
a = dict(sampel, cuaca="Cerah", tingkat="Aman", saran="A")
b = dict(sampel, cuaca="Hujan Ringan", tingkat="Perhatian", saran="B", desa_kelurahan="Uji")
for grup in ([a,b],[b,a]):
    hasil = c.ringkas_kecamatan(grup)[0]
    assert hasil["cuaca_dominan"] == "Cerah / Hujan Ringan"
    assert "Uji" in hasil["saran"] and hasil["saran"].endswith("B")
print("SEMUA UJI LULUS")
