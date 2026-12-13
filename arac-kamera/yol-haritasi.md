# Tiggo 7 Pro Max — 360 Kamera Erişimi Yol Haritası

**Amaç:** Üniteye ADB ile bağlanıp 360 kameraya Android tarafından erişilip erişilemeyeceğini **sadece bakarak** anlamak.
Bu aşamada hiçbir şey kurulmaz, hiçbir ayar değiştirilmez.

## Bilinenler

| Bilgi | Değer |
|---|---|
| Proje kodu | T19C (Tiggo 7 Pro Max), INT |
| Donanım | HW200 |
| Ekran yazılımı | SW 02.01.00 |
| Yazılım tarihi | 17 Mayıs 2024 |
| Mimari | QNX + Android (iki sistem birlikte) |
| Mühendislik menüsü kamera testi | DMS (yeşil ekran), OMS (boş), DVR (boş) — 360 kameralar listede yok |
| 360 davranışı | Açılışta anında geliyor, açılışta ve sonrasında ekran aynı |

## Gerekenler

- Android telefon, **Chrome** yüklü
- USB-C OTG adaptörü
- **USB-A ↔ USB-A veri kablosu**

## Aşama 1 — Bağlantı

1. Araç **P'de**, kontak açık.
2. Yerel ayarlar → Sistem → sağ köşeye 7-8 kez dokun → **工程模式** açılır.
3. **USB2.0认证** → **USB1** sütunu → en alttaki **DEVICE眼图**. Başka düğmeye dokunma.
4. Telefon → OTG → USB-A kablo → orta konsoldaki **USB-A** portu. Telefonda "uygulama seç" çıkarsa kapat.
5. Telefonda Chrome → `https://app.tangoapp.dev` → **Connect / Add device** → aracı seç.
6. Araç ekranında "USB hata ayıklamaya izin ver?" çıkarsa **İzin ver**.

| Sonuç | Ne yapılır |
|---|---|
| Bağlandı | Aşama 2 |
| Listede cihaz yok | DEVICE modu açık mı, kablo veri kablosu mu kontrol et |
| "unauthorized" / hata | Muhtemelen **adbauth.key** engeli. Dur, ekran görüntüsünü gönder |

## Aşama 2 — Keşif (sadece okuma)

Tango → **Shell / Terminal**. Komutları **tek tek** çalıştır, her çıktının ekran görüntüsünü al.

**K1 — Android sürümü ve sistem türü**
```
getprop ro.build.version.release; getprop ro.build.version.sdk; getprop ro.build.characteristics; getprop ro.product.model
```

**K2 — Android'in gördüğü kameralar**
```
dumpsys media.camera | grep -iE "number of camera|camera id|facing"
```

**K3 — Kamera/360 servisleri**
```
service list | grep -iE "evs|avm|camera|dvr|panor|surround"
```

**K4 — Kamera/360 uygulamaları**
```
pm list packages | grep -iE "avm|360|camera|dvr|evs|panor|surround"
```

**K5 — EN ÖNEMLİSİ:** Önce tuşla **4 kameralı 360 ekranını aç**, sonra çalıştır:
```
dumpsys activity activities | grep -iE "ResumedActivity"
```

**K6 — 360 ekranı açıkken:**
```
dumpsys SurfaceFlinger --list
```

## Aşama 3 — Karar

| Sonuç | Anlamı | Kamera projesi |
|---|---|---|
| K5'te 360 açıkken bir Android uygulaması görünüyor | 360 ekranı Android'de çiziliyor | ✅ Mümkün |
| K2'de 4+ kamera, ya da K3'te `evs` / `avm` servisi | Android'de kamera köprüsü var | ✅ Mümkün, normal uygulamayla |
| K4'te 360/avm/dvr uygulaması var ama K5'te yok | Karma yapı | 🟡 Belki, detaylı bakılır |
| Hiçbiri yok | 360 tamamen QNX'te | ❌ Kendi uygulamamızla çok zor |

## Kurallar

- Sadece bu listedeki komutlar çalıştırılır. `setprop`, `settings put`, `pm install`, `am` gibi komutlar sorulmadan çalıştırılmaz.
- İş bitince: Tango'da **Disconnect** → kabloyu çıkar → DEVICE modunu kapat ya da üniteyi yeniden başlat.
- DEVICE modu açıkken USB1 portu bellek/CarPlay için çalışmaz.
- Çıktılarda VIN / seri numarası varsa paylaşmadan önce kapat.
