"""Fungsi bersama."""
import csv, time, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs" / "data"
WITA = timezone(timedelta(hours=8))
SUMBER = "BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)"
UA = "cuaca-berau/1.0 (Diskominfo Kab. Berau)"


def sekarang():
    return datetime.now(WITA).replace(tzinfo=None, microsecond=0)


def unduh(url, coba=3):
    for i in range(coba):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if i == coba - 1:
                raise
            time.sleep(5 * (i + 1))


def baca_csv(path):
    if not Path(path).exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tulis_csv(path, baris, kolom):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolom, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(baris)
