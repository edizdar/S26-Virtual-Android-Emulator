# S26 Virtual Android — Türkçe Samsung Galaxy S26 Sanal Telefon

[![Lisans: MIT](https://img.shields.io/badge/Lisans-MIT-2B6EF2.svg)](LICENSE)
[![Platform: Windows 10/11](https://img.shields.io/badge/Platform-Windows%2010%2F11%2064--bit-0078D6.svg)](#gereksinimler)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](#gereksinimler)
[![Arayüz: PySide6](https://img.shields.io/badge/Aray%C3%BCz-PySide6%20(Qt%206)-41CD52.svg)](#mimari)

**S26 Virtual Android**, Windows bilgisayarınızda **%100 Türkçe** arayüzle, reklamsız, hafif ve tam donanım kontrolüyle çalışan gerçek bir **Samsung Galaxy S26** sanal Android telefon masaüstü uygulamasıdır.

> **Geliştirici:** [Erol Dizdar](https://www.eroldizdar.tr) — [https://www.eroldizdar.tr](https://www.eroldizdar.tr)

---

## Ekran Görüntüleri

| Ana Arayüz ve Araçlar | Türkçe Donanım Ayarları |
| :---: | :---: |
| ![S26 Virtual Android Ana Ekran](docs/assets/screenshot-main.png) | ![S26 Virtual Android Donanım Ayarları](docs/assets/screenshot-donanim.png) |

---

## Neden S26 Virtual Android?
- **Reklamsız ve Temiz:** BlueStacks / LDPlayer gibi ağır, reklamlı ve arka planda servis bırakan emülatörlerin aksine pencereyi kapattığınızda RAM ve CPU kullanımı **%0'a düşer**.
- **Google'ın İngilizce Emülatör Çerçevesi Yok:** Resmi Android Emulator arka planda tamamen gizli (`-no-window`) çalışır; siz yalnızca **Samsung Galaxy S26** çerçevesi ve **%100 Türkçe** kontrol panelini görürsünüz.
- **Gerçek Android + Google Play Store:** WhatsApp, Instagram, YouTube, mobil oyunlar ve geliştirici testleri birebir gerçek telefon gibi çalışır ve verileriniz kalıcı olarak kaydedilir.

---

## Tüm Özellikler

### Telefon Deneyimi ve Arayüz
- **Samsung Galaxy S26 Çerçeve Tasarımı:** Koyu Titanium/One UI estetiği, üst-orta kamera deliği ve ekranınızın DPI ölçeğine göre otomatik boyutlanan pencere.
- **60 FPS Gecikmesiz Görüntü:** [scrcpy](https://github.com/Genymobile/scrcpy) üzerinden Direct3D11 donanım hızlandırmalı, tam fare/dokunma, kaydırma ve bilgisayar klavyesi destekli ekran.
- **Samsung One UI Alt Sanal Tuşlar:** Telefon ekranının hemen altında her zaman erişilebilir **`|||`** (Son Uygulamalar), **`◯`** (Ana Ekran) ve **`◁`** (Geri) tuşları.
- **Canlı Sistem Monitörü:** Üst panelde anlık bağlantı durumu (*Çalışıyor / Başlatılıyor / Kapalı*) ve canlı RAM kullanımı (GB/MB).

### Hızlı Kontroller
- **Güç / Kilit**, **Ses Aç**, **Ses Kıs**
- **Dikey / Yatay Ekran Döndürme** (çerçeve otomatik yatay moda geçer)
- **Tek Tıkla Ekran Görüntüsü** (`screenshots/` klasörüne PNG olarak kaydedilir)
- **Geri**, **Ana Ekran**, **Son Uygulamalar**

### %100 Türkçe Ayarlar Paneli
1. **Araçlar Sekmesi:**
   - Tek tıkla `.apk` uygulama/oyun kurma
   - Bilgisayardan telefonun `Downloads` klasörüne dosya gönderme
   - Ekran görüntüleri klasörünü açma
   - Android sistem dil ayarlarını tek tıkla açma
   - Ekran bağlantısını yenileme ve Temiz Yeniden Başlatma (*Cold Boot*)
2. **Donanım Sekmesi (`config.ini` yönetimi):**
   - **Ekran Profilleri:** *Samsung Galaxy S26 (FHD+ 1080×2340)*, *Samsung Galaxy S26 Ultra (QHD+ 1440×3120)*, *Hafif Mod (HD+ 720×1560)*
   - **RAM Bellek:** 2 GB – 12 GB
   - **İşlemci (CPU):** 2 – 8 Çekirdek
   - **Yenileme Hızı:** 60 Hz / 90 Hz / 120 Hz
   - **GPU Hızlandırma:** Host Ekran Kartı / Otomatik / Yazılım Uyumluluk Modu
   - **Dahili Depolama:** 8 GB – 64 GB
   - **Kamera:** Arka ve Ön kamera için Sanal Sahne / Bilgisayar Kamerası (Webcam) / Emulated
   - **Hızlı Açılış (Quick Boot):** Açık / Kapalı
3. **Konum & Ağ Sekmesi:**
   - **GPS Değiştirici:** Hazır şehirler (*İstanbul, Ankara, İzmir, Antalya, Londra, New York, Tokyo*) veya özel Enlem/Boylam girişi
   - **Mobil Ağ Hızı Simülasyonu:** Tam Hız (5G/Wi-Fi), 4G/LTE, 3G (UMTS), 2G (EDGE)
   - **Gelen Arama ve Sahte SMS Simülasyonu:** İstediğiniz numaradan arama başlatma/bitirme ve SMS gönderme
4. **Batarya Sekmesi:**
   - **Pil Seviyesi:** %0 – %100 canlı kaydırıcı
   - **Şarj Durumu:** Şarj kablosu takılı / pil kullanımında geçişi

---

## Gereksinimler
- **İşletim Sistemi:** Windows 10 veya Windows 11 (64-bit) — BIOS sanallaştırma (Intel VT-x / AMD-V) aktif
- **Python:** 3.10 veya üzeri
- **Android SDK:** `emulator`, `platform-tools`, `cmdline-tools` ve Google Play içeren bir `x86_64` sistem imajı

---

## Hızlı Kurulum (2 Adım)
1. Depoyu indirin veya klonlayın:
   ```bash
   git clone https://github.com/edizdar/S26-Virtual-Android-Emulator.git
   cd S26-Virtual-Android-Emulator
   ```
2. **`kurulum.bat`** dosyasına çift tıklayın.
   - Otomatik olarak `.venv` sanal ortamını oluşturur, `PySide6` paketini kurar, en güncel taşınabilir `scrcpy` sürümünü indirir, `Samsung_Galaxy_S26` profilini hazırlar ve kurulum bitince uygulamayı otomatik başlatır.
3. Sonraki kullanımlarda doğrudan **`Samsung-Galaxy-S26.vbs`** dosyasına çift tıklayarak (siyah komut penceresi olmadan) başlatabilirsiniz.

---

## Detaylı Dokümantasyon
Kurulum ayrıntıları, mimari yapı, ortam değişkenleri ve sorun giderme rehberi için detaylı dokümana göz atın:
- 📘 **[Detaylı Dokümantasyon (docs/DOKUMANTASYON.md)](docs/DOKUMANTASYON.md)**
- 📝 **[Blog Tanıtım Yazısı (docs/BLOG_TANITIM_YAZISI.md)](docs/BLOG_TANITIM_YAZISI.md)**

---

## Geliştirici
- **Erol Dizdar**
- Web: **[https://www.eroldizdar.tr](https://www.eroldizdar.tr)**
- GitHub: **[https://github.com/edizdar](https://github.com/edizdar)**

## Lisans
Bu proje [MIT Lisansı](LICENSE) altında açık kaynak olarak sunulmaktadır.
