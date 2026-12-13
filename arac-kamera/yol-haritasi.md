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

## Bulgular (13 Aralık 2026, ilk ADB oturumu)

Bağlantı: Telefon + OTG + USB-A/A kablo + USB1 DEVICE modu + Tango. **adbauth.key engeli yok.**

| Kontrol | Sonuç |
|---|---|
| Üretici / cihaz | DesaySV / CT7 |
| İşlemci / mimari | `msmnile_gvmq` → Snapdragon SA8155P, Android QNX içinde sanal makine |
| Android | 11 (SDK 30) |
| K2 Camera2 | 1 kamera (Back) |
| K3 servisler | Sadece standart `media.camera` |
| K3b HAL | ✅ `android.hardware.automotive.evs@1.0/1.1::IEvsEnumerator` ✅ `vendor.qti.automotive.qcarcam@1.0::IQcarCamera` |
| K3c Desay servisleri | CabinLan, Dsp, VehicleDevice (IVDBus), VehicleService, Watchdog |
| K4b paketler | `com.desaysv.ivi.vds.rvc` (geri görüş/kamera), `vds.carstate`, `materialvehicle.t19c` (3D araç modeli), `meterinteraction`, `tboxinfo`, `usbpicture` ... |

**Ara sonuç:** Android tarafında EVS ve QCarCam kamera köprüleri var. 360 görüntüsüne Android'den erişim yolu mevcut.
Açık soru: normal (sistem olmayan) bir uygulama bu köprülere SELinux/izin açısından erişebilir mi?

### İkinci tur

| Kontrol | Sonuç |
|---|---|
| K5 (360 açıkken?) | `com.desaysv.vehiclesetting/.ui.activity.SettingActivity` — 360 ayrı bir Activity olarak görünmüyor (360'ın gerçekten açık olduğu teyit edilecek) |
| K7 RVC uygulaması | `/product/app/SVVDSRvc`, **sharedUser = android.uid.system (1000)**, CAMERA izni sistemden sabit |
| K8 SELinux | **Enforcing** |
| K8 araçlar | `android.automotive.evs.manager@1.1`, `evs_ais_app`, `android.hardware.automotive.evs@1.1-ais`, `qcarcam_edrm_rvc`, `qcarcam_test`, `qcarcam_hidl_test` |

**Yorum:** 360/RVC sistem kimliğiyle (uid 1000) çalışıyor; EVS'e o yüzden erişebiliyor. SELinux açık olduğu için normal bir uygulama EVS'e doğrudan erişemeyebilir.
Kalan umut: Android'in gördüğü tek Camera2 kamerası (id 0) RVC'nin kullandığı görüntü mü? Normal uygulama CAMERA izniyle bu kamerayı açabilir.

### Üçüncü tur

| Kontrol | Sonuç |
|---|---|
| K5 tekrar | Yine `vehiclesetting/SettingActivity` |
| K9 kamera 0 istemcileri | Sadece `com.desaysv.engmode` (12-12 16:32–16:37, mühendislik menüsü kamera testi) → **kamera 0 = DMS sürücü kamerası**, RVC/360 kullanmıyor |
| K10 pencereler | iflytek ses, NavigationBar, StatusBar, vehiclesetting, `engmode/USBAuthActivity`, `engmode/MainActivity`, setting, launcher — **RVC/360 penceresi yok** |
| K11 | Sadece alan adları görüldü, değerler okunmadı (gerek kalmadı) |

**Yorum (360'ın açık olduğu teyit edilirse):** 360 görüntüsü Android pencere sisteminden geçmiyor; büyük ihtimalle `qcarcam_edrm_rvc` doğrudan ekran katmanına basıyor ya da QNX çiziyor.
Normal bir uygulama için Camera2 yolu kapalı (kamera 0 = DMS), EVS yolu sadece sistem kimliğine açık.
