# S26 Virtual Android — Detaylı Teknik ve Kullanım Dokümantasyonu

**Geliştirici:** Erol Dizdar — [https://www.eroldizdar.tr](https://www.eroldizdar.tr)  
**GitHub Deposu:** [https://github.com/edizdar/S26-Virtual-Android-Emulator](https://github.com/edizdar/S26-Virtual-Android-Emulator)

---

## 1. Mimari Genel Bakış

`S26 Virtual Android`, üç temel bileşeni tek bir hafif Windows masaüstü uygulamasında birleştirir:

1. **Android Sanallaştırma Motoru (Headless QEMU + AEHD/WHPX):**
   - `app/backend.py`, resmi Android Emulator'ü `-no-window -gpu host -no-boot-anim` parametreleriyle tamamen görünmez (headless) olarak başlatır.
   - Böylece Google'ın İngilizce pencere çerçevesi ve yan araç çubuğu hiç açılmaz.
2. **Düşük Gecikmeli Görüntü Aktarımı (`scrcpy` + Qt 6 `createWindowContainer`):**
   - `app/screen_widget.py`, `scrcpy` istemcisini çerçevesiz (`--window-borderless`) olarak başlatır ve Win32 `HWND` kimliğini Qt 6'nın `QWindow.fromWinId` + `QWidget.createWindowContainer` yapısıyla doğrudan Samsung Galaxy S26 çerçevesinin içine gömer.
   - Fare tıklamaları, sürükleme hareketleri, tekerlek kaydırma ve bilgisayar klavyesi gecikmesiz olarak Android'e aktarılır.
3. **%100 Türkçe Kontrol ve Ayarlar Arayüzü (`PySide6`):**
   - `app/main.py`, tüm kullanıcı arayüzünü, donanım yapılandırmasını (`config.ini`) ve canlı emülatör konsol komutlarını (`adb emu ...`) çok iş parçacıklı (`QThread`) olarak yönetir; arayüz hiçbir işlemde donmaz.

---

## 2. Klasör ve Dosya Yapısı

```text
S26-Virtual-Android/
├── app/
│   ├── main.py              # PySide6 (Qt 6) ana pencere, Samsung çerçeve, alt sanal tuşlar ve 4 sekmeli Türkçe panel
│   ├── backend.py           # AVD config.ini okuma/yazma, emulator yaşam döngüsü, ADB ve konsol komutları
│   └── screen_widget.py     # scrcpy yaşam döngüsü ve Qt 6 pencere gömme bileşeni
├── scripts/
│   └── setup.ps1            # Python .venv, PySide6, scrcpy ve Samsung_Galaxy_S26 AVD kurulum otomasyonu
├── docs/
│   ├── DOKUMANTASYON.md     # Bu teknik ve kullanım dokümanı
│   └── BLOG_TANITIM_YAZISI.md # Blog tanıtım yazısı taslağı
├── kurulum.bat              # Tek tıkla kurulum ve otomatik ilk başlatma
├── Samsung-Galaxy-S26.vbs   # Siyah konsol ekranı açmadan tek tıkla uygulama başlatıcı
├── requirements.txt         # Python bağımlılık listesi (PySide6>=6.6.0)
├── .gitignore               # .venv, tools, screenshots vb. yerel dosyaları hariç tutar
├── LICENSE                  # MIT Lisansı
└── README.md                # Proje tanıtım sayfası
```

---

## 3. Kurulum Ayrıntıları

### Otomatik Kurulum (`kurulum.bat`)
`kurulum.bat` çalıştırıldığında `scripts/setup.ps1` sırasıyla şu 4 adımı gerçekleştirir:
1. Sistemde `python` (veya `py`) komutunu bulur ve proje içine izole `.venv` ortamı kurar.
2. `.venv\Scripts\python.exe -m pip` üzerinden `PySide6` kütüphanesini yükler.
3. `tools/scrcpy/` klasöründe `scrcpy.exe` yoksa GitHub Genymobile resmi sürümlerinden en güncel 64-bit Windows paketini indirip açar.
4. `ANDROID_HOME` / `ANDROID_SDK_ROOT` / `%LOCALAPPDATA%\Android\Sdk` yollarında Android SDK'yı bulur; `Samsung_Galaxy_S26` AVD mevcut değilse yüklü en yeni Google Play `x86_64` imajıyla oluşturur ve optimize eder.

### Ortam Değişkenleri (İsteğe Bağlı Özelleştirme)
- `ANDROID_HOME` veya `ANDROID_SDK_ROOT`: Özel bir Android SDK yolu kullanmak isterseniz tanımlayabilirsiniz.
- `ANDROID_AVD_HOME`: AVD klasörünüz varsayılan `%USERPROFILE%\.android\avd` dışında ise belirtebilirsiniz.
- `S26_AVD_NAME`: Farklı bir AVD profilini çalıştırmak isterseniz adını verebilirsiniz (varsayılan: `Samsung_Galaxy_S26`).

---

## 4. Özellik Rehberi

### Alt Sanal Gezinme Çubuğu (Samsung One UI Düzeni)
Telefon ekranının hemen altındaki sabit çubuk tam ekran oyun veya videolarda bile her zaman aktiftir:
- **`|||`** — Son Uygulamalar (`KEYCODE_APP_SWITCH` / `187`)
- **`◯`** — Ana Ekran (`KEYCODE_HOME` / `3`)
- **`◁`** — Geri (`KEYCODE_BACK` / `4`)

### Donanım Ayarları (`Donanım` Sekmesi)
Yaptığınız değişiklikler `Samsung_Galaxy_S26.avd/config.ini` dosyasına yazılır ve cihaz temiz başlatma (*Cold Boot*) ile yeni donanımla açılır:
- **Ekran Profilleri:**
  - *Samsung Galaxy S26 (FHD+)*: `1080×2340`, `420 DPI`
  - *Samsung Galaxy S26 Ultra (QHD+)*: `1440×3120`, `520 DPI`
  - *Hafif Mod (HD+)*: `720×1560`, `320 DPI` (düşük donanımlı bilgisayarlar için önerilir)
- **RAM:** 2 GB – 12 GB (günlük kullanım için 4–6 GB idealdir)
- **CPU:** 2 – 8 çekirdek
- **GPU Modu:**
  - `host`: Bilgisayarın ekran kartını doğrudan kullanır (en yüksek FPS)
  - `auto`: Emülatörün otomatik seçimine bırakır
  - `swiftshader_indirect`: Ekran kartı sürücü sorunu yaşayan sistemler için yazılım modu

### Konum, Ağ, Arama, SMS ve Batarya Simülasyonu
Tüm bu ayarlar telefon açıkken anında (`adb emu` konsol arayüzüyle) uygulanır, yeniden başlatma gerektirmez:
- **GPS:** Seçilen şehrin veya girilen Enlem/Boylam değerlerinin anlık olarak Android konum servisine aktarılması (`geo fix`).
- **Ağ Hızı:** `full` (5G/Wi-Fi), `lte`, `umts`, `edge` profilleri.
- **Arama & SMS:** Uygulama geliştiricileri için gelen çağrı ve SMS bildirim akışlarını test etme (`gsm call`, `gsm cancel`, `sms send`).
- **Batarya:** Pil yüzdesi (`power capacity`) ve şarj kablosu takılı/çıkarılı durumu (`power ac on/off`).

---

## 5. Verilerin Kaydedilmesi ve Kapatma
- Uygulama penceresini sağ üst **X** tuşundan kapattığınızda önce `scrcpy` sonlandırılır, ardından Android'e güvenli kapatma (`adb emu kill`) gönderilir.
- Yüklediğiniz tüm uygulamalar, Google hesapları, oyun kayıtları ve dosyalar sanal telefonun dahili hafızasında kalıcı olarak saklanır.
- Pencere kapandığında arka planda hiçbir süreç kalmaz (**0 MB RAM / %0 CPU**).

---

## 6. Sorun Giderme
- **Ekran "Ekran bağlanıyor..." yazısında kalırsa:** *Araçlar* sekmesindeki **Ekranı Yeniden Bağla** butonuna tıklayın.
- **İlk açılış yavaşsa:** İlk önyükleme 30–60 saniye sürebilir; *Hızlı Açılış (Quick Boot)* açık olduğu için sonraki açılışlar birkaç saniyede tamamlanır.
- **Ekran kartı kaynaklı siyah ekran olursa:** *Donanım* sekmesinden **GPU Hızlandırma** seçeneğini *Yazılım (Uyumluluk Modu)* yapıp **Kaydet ve Yeniden Başlat** butonuna basın.
- **Android içi dili Türkçe yapmak için:** *Araçlar* → **Telefon Dil Ayarlarını Aç (Türkçe)** butonuna tıklayıp listeden *Türkçe (Türkiye)* ekleyip 1. sıraya taşıyın.
