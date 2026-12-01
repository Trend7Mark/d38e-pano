#!/usr/bin/env python3
"""Aksa Doğalgaz'ın 'Üst Isıl ve Hacim Düzeltme Katsayıları' sayfasındaki aylık
değerleri indirip dogalgaz-katsayi.json dosyasına yazar.

Her il için il merkezinin (ilçe adı il adıyla aynı ya da 'Merkez') değerleri alınır:
  dk  = hacim düzeltme katsayısı (21 mbar servis basıncı, konut)
  ofid = ortalama fiili üst ısıl değer (kcal/m³)
Yalnızca Python standart kütüphanesini kullanır.
"""
import datetime, json, re, sys, urllib.request

URL = "https://www.aksadogalgaz.com.tr/tr/musteri-hizmetleri/fiyat-tarifeleri/ust-isil-ve-hacim-duzeltme-katsayilari"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
ADLAR = {"AFYON": "AFYONKARAHİSAR"}


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def num(s):
    return float(s.replace(".", "").replace(",", "."))


def main(out_path):
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (dogalgaz-katsayi)"})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8").replace('\\"', '"')
    recs = [json.loads(m) for m in re.findall(r'\{"il":"[^{}]*?"region":"[^"]*"\}', html)]
    if len(recs) < 1000:
        sys.exit(f"Beklenenden az kayıt bulundu ({len(recs)}); sayfa yapısı değişmiş olabilir.")
    iller = {}
    for r in recs:
        if r.get("month") not in AYLAR or not (r["ilce"] == r["il"] or r["ilce"] == "Merkez"):
            continue
        il = tr_upper(r["il"])
        il = ADLAR.get(il, il)
        key = f'{int(r["year"]):04d}-{AYLAR.index(r["month"]) + 1:02d}'
        try:
            iller.setdefault(il, {})[key] = [num(r["dk21"]), num(r["ofid"])]
        except (KeyError, ValueError):
            continue
    if "GÜMÜŞHANE" not in iller:
        sys.exit("Gümüşhane verisi bulunamadı; dosya değiştirilmedi.")
    data = {
        "kaynak": URL,
        "aciklama": "dk: hacim düzeltme katsayısı (21 mbar), ofid: ortalama fiili üst ısıl değer (kcal/m³)",
        "iller": {il: dict(sorted(v.items())) for il, v in sorted(iller.items())},
    }
    try:
        old = json.load(open(out_path, encoding="utf-8"))
        if old.get("iller") == data["iller"]:
            print("Değişiklik yok.")
            return
    except (OSError, ValueError):
        pass
    data["guncellendi"] = datetime.date.today().isoformat()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    son = max(data["iller"]["GÜMÜŞHANE"])
    print(f"{len(data['iller'])} il yazıldı; Gümüşhane son ay: {son}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dogalgaz-katsayi.json")
