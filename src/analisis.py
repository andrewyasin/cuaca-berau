"""Analisis sains data atas riwayat prakiraan:
1) Data Analyst     : persentase slot hujan per kecamatan
2) Data Scientist   : seberapa sering BMKG merevisi prakiraan untuk waktu yang sama
3) ML Engineer      : pengelompokan kecamatan berpola cuaca mirip (K-Means)
Catatan: ini analisis atas PRAKIRAAN, bukan atas pengamatan lapangan."""
import pandas as pd


from umum import ROOT, DATA

MIN_HARI = 30


def jalankan(riwayat=ROOT / "riwayat", keluar=DATA):
    berkas = sorted(riwayat.glob("*.csv.gz"))
    if not berkas:
        return print("Belum ada riwayat.")
    df = pd.concat([pd.read_csv(f) for f in berkas], ignore_index=True)
    df["hujan"] = df["cuaca"].str.contains("Hujan", case=False)
    akhir = df.sort_values("analisis_utc").drop_duplicates(["adm4", "waktu_wita"], keep="last")
    fitur = akhir.groupby("kecamatan").agg(
        persen_slot_hujan=("hujan", "mean"), suhu_rata=("suhu_c", "mean"),
        kelembapan_rata=("kelembapan_persen", "mean"), angin_rata=("angin_kmj", "mean"))
    fitur["persen_slot_hujan"] *= 100

    ubah = df.groupby(["kecamatan", "adm4", "waktu_wita"])["hujan"].agg(["nunique", "size"])
    ubah = ubah[ubah["size"] > 1]
    fitur["persen_revisi_hujan"] = (ubah["nunique"] > 1).groupby("kecamatan").mean() * 100

    hari = df["diambil_wita"].str[:10].nunique()
    fitur["klaster"] = "menunggu data"
    if hari >= MIN_HARI and len(fitur) >= 3:
        from sklearn.cluster import KMeans
        from sklearn.preprocessing import StandardScaler
        x = StandardScaler().fit_transform(fitur.iloc[:, :4])
        label = KMeans(n_clusters=3, n_init=20, random_state=42).fit_predict(x)
        fitur["klaster"] = [f"Kelompok {i + 1}" for i in label]
    fitur["hari_data"] = hari
    fitur.round(2).reset_index().to_csv(keluar / "analisis_kecamatan.csv", index=False)
    print(f"Analisis selesai: {hari} hari data.")


if __name__ == "__main__":
    jalankan()
