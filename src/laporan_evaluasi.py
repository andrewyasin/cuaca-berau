"""Susun laporan evaluasi bulanan dari log mutu. Pakai: python src/laporan_evaluasi.py 2027-01"""
from pathlib import Path
import sys
from umum import ROOT, DATA, baca_csv, sekarang


def jalankan(bulan):
    from datetime import datetime
    datetime.strptime(bulan, "%Y-%m")
    log = [r for r in baca_csv(DATA / "mutu_log.csv") if r["waktu_wita"].startswith(bulan)]
    if not log:
        sys.exit(f"Tidak ada log untuk {bulan}.")
    rata = lambda k: sum(float(r[k]) for r in log if r[k]) / max(1, sum(1 for r in log if r[k]))
    lolos = sum(float(r["kelengkapan_persen"]) >= 80 for r in log)
    hari = len({r["waktu_wita"][:10] for r in log})
    baris = sum(int(r["jumlah_baris"]) for r in log)
    hasil = [
        ("Keberhasilan eksekusi (lolos gerbang mutu)", "≥ 95%", 100 * lolos / len(log), 95, "min"),
        ("Kelengkapan lokasi rata-rata", "≥ 95%", rata("kelengkapan_persen"), 95, "min"),
        ("Validitas nilai rata-rata", "≥ 99%", rata("validitas_persen"), 99, "min"),
        ("Umur analisis BMKG rata-rata (jam)", "≤ 18", rata("umur_analisis_jam"), 18, "maks"),
        ("Jumlah duplikat", "0", sum(int(r["duplikat"]) for r in log), 0, "maks"),
    ]
    out = [f"# Evaluasi Cuaca Berau — {bulan}",
           f"\nDisusun otomatis {sekarang():%d-%m-%Y %H:%M} WITA. Sumber data: BMKG.\n",
           f"- Hari dengan data: {hari}\n- Jumlah eksekusi tercatat: {len(log)}",
           f"- Total baris diproses (termasuk pengambilan berulang): {baris:,}\n",
           "## Penjaminan kualitas\n", "| Indikator | Target | Capaian | Status |", "|---|---|---|---|"]
    for nama, target, v, batas, arah in hasil:
        if nama.startswith("Umur") and not any(r["umur_analisis_jam"] for r in log):
            out.append(f"| {nama} | {target} | — | Belum terukur |")
            continue
        ok = v >= batas if arah == "min" else v <= batas
        out.append(f"| {nama} | {target} | {v:.2f} | {'Tercapai' if ok else 'Belum tercapai'} |")
    laut = [r for r in baca_csv(DATA / "mutu_maritim_log.csv") if r["waktu_wita"].startswith(bulan)]
    if laut:
        ok = sum(float(r["kelengkapan_persen"]) == 100 for r in laut)
        out += ["\n## Cuaca maritim\n",
                f"- Eksekusi tercatat: {len(laut)}\n- Eksekusi lengkap (2 perairan): {100 * ok / len(laut):.2f}%",
                f"- Validitas rata-rata: {sum(float(r['validitas_persen']) for r in laut) / len(laut):.2f}%"]
    out += ["\n## Diisi penanggung jawab\n", "### Pemanfaatan data bulan ini (siapa, untuk apa, bukti)\n",
            "### Kendala dan penyebab\n", "### Tindak lanjut, penanggung jawab, tenggat\n",
            "### Pengesahan\n\nDisusun oleh: ....................  \nDiperiksa oleh: ....................\n"]
    if bulan == "2026-12":
        out.append((Path(__file__).resolve().parents[1] / "dokumen/Uji-awal-2026-12.md").read_text(encoding="utf-8"))
    path = ROOT / "dokumen" / f"Laporan-Evaluasi-{bulan}.md"
    path.write_text("\n".join(out), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    jalankan(sys.argv[1] if len(sys.argv) > 1 else f"{sekarang():%Y-%m}")
