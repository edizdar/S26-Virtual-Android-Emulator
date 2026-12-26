# S26 Virtual Android Emulator

[![Sürüm: v1.1.0](https://img.shields.io/badge/Version-v1.1.0-2B6EF2.svg)](https://github.com/edizdar/S26-Virtual-Android-Emulator/releases/tag/v1.1.0)
[![Lisans: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform: Windows 10/11](https://img.shields.io/badge/Platform-Windows%2010%2F11%2064--bit-0078D6.svg)](#türkçe)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](#türkçe)
[![UI: PySide6](https://img.shields.io/badge/UI-PySide6%20(Qt%206)-41CD52.svg)](#türkçe)

[Türkçe](#türkçe) | [English](#english) | [Wiki](https://github.com/edizdar/S26-Virtual-Android-Emulator/wiki) | [Releases](https://github.com/edizdar/S26-Virtual-Android-Emulator/releases)

> **Geliştirici / Developer:** [Erol Dizdar](https://www.eroldizdar.tr) — [https://www.eroldizdar.tr](https://www.eroldizdar.tr)

## Ekran Görüntüleri / Screenshots

| Ana Arayüz ve Araçlar / Main UI & Tools | Donanım Ayarları / Hardware Settings |
| :---: | :---: |
| ![S26 Virtual Android Ana Ekran](docs/assets/screenshot-main.png) | ![S26 Virtual Android Donanım Ayarları](docs/assets/screenshot-donanim.png) |

---

## Türkçe

**S26 Virtual Android Emulator**, Windows bilgisayarınızda **%100 Türkçe** arayüzle, reklamsız, hafif ve tam donanım kontrolüyle çalışan gerçek bir **Samsung Galaxy S26** sanal Android telefon masaüstü uygulamasıdır.

### Öne Çıkan Özellikler
- **Reklamsız ve Hafif:** Resmi Android Emulator arka planda gizli (`-no-window`) çalışır; pencereyi kapattığınızda RAM ve CPU kullanımı **%0'a düşer**.
- **Gerçek Android + Google Play Store:** WhatsApp, Instagram, YouTube, oyunlar ve test araçları kalıcı depolamayla gerçek telefon gibi çalışır.
- **60 FPS Gömülü Ekran:** `scrcpy` OpenGL renderer ile gecikmesiz görüntü; açılışta `wm size/density reset` ile doğal dikey **1080×2340 @ 420 DPI** görünüm.
- **Samsung One UI Alt Sanal Tuşlar:** Her zaman erişilebilir `|||` (Son Uygulamalar), `◯` (Ana Ekran) ve `◁` (Geri).
- **Ayrı Ekran Görüntüsü Seçenekleri:** Tek tıkla **PC'ye** (`screenshots/`) veya doğrudan **Telefon Galerisine** (`Pictures/Screenshots`).
- **%100 Türkçe Kontrol Paneli:**
  - **Araçlar:** APK kurma, PC'den telefona dosya gönderme, PC/Telefon ekran görüntüsü, dil ayarları, ekranı yeniden bağlama, temiz başlatma (*Cold Boot*).
  - **Donanım (Açılır Menülü):** Ekran profili (`S26 FHD+`, `S26 Ultra QHD+`, `Hafif HD+`), RAM (2–12 GB), CPU (2–8 çekirdek), 60/90/120 Hz, GPU modu, depolama (8–64 GB), ön/arka kamera, Hızlı Açılış.
  - **Konum & Ağ:** Hazır şehirler veya koordinatla GPS, 5G/LTE/3G/2G ağ hızı, gelen arama ve SMS simülasyonu.
  - **Batarya:** Pil seviyesi (%0–%100) ve şarj durumu.

### Gereksinimler
- Windows 10 / 11 (64-bit), BIOS sanallaştırma aktif (Intel VT-x / AMD-V)
- Python 3.10+
- Android SDK (`emulator`, `platform-tools`, `cmdline-tools` ve Google Play içeren `x86_64` sistem imajı)

### Hızlı Kurulum ve Kullanım
1. Depoyu indirin veya klonlayın:
   ```bash
   git clone https://github.com/edizdar/S26-Virtual-Android-Emulator.git
   cd S26-Virtual-Android-Emulator
   ```
2. **`kurulum.bat`** dosyasına çift tıklayın (otomatik `.venv`, `PySide6`, taşınabilir `scrcpy` ve `Samsung_Galaxy_S26` profil kurulumu yapar ve uygulamayı açar).
3. Sonraki kullanımlarda **`Samsung-Galaxy-S26.vbs`** dosyasına çift tıklayın.

### Yeni Bilgisayara Geçiş ve Yedekleme
1. Yeni Windows bilgisayarda depoyu klonlayıp **`kurulum.bat`** dosyasını çalıştırın (`.venv`, `PySide6`, `scrcpy` ve yeni `Samsung_Galaxy_S26` profili otomatik hazırlanır).
2. Mevcut telefon verilerinizi ve yüklü uygulamalarınızı taşımak istiyorsanız, emülatör **tamamen kapalıyken** aşağıdaki klasör ve dosyayı yeni bilgisayardaki aynı konuma kopyalayın:
   - `C:\Users\<kullanıcı>\.android\avd\Samsung_Galaxy_S26.avd`
   - `C:\Users\<kullanıcı>\.android\avd\Samsung_Galaxy_S26.ini` *(dosya içindeki kullanıcı yolunu yeni kullanıcı adınıza göre güncelleyin)*

### Uyarılar — Yapılması ve Yapılmaması Gerekenler

**Yapılması Gerekenler:**
- BIOS/UEFI üzerinden donanım sanallaştırmayı (**Intel VT-x / AMD-V**) etkin tutun.
- Ekran kartı sürücülerinizi **OpenGL 4.6** destekli güncel WHQL sürümde tutun (`-gpu host` ve `scrcpy` donanım hızlandırmalı OpenGL gerektirir).
- Hızlandırma (`AEHD`) hatası alırsanız Windows özelliklerinden **Hyper-V**, **Sanal Makine Platformu (`VirtualMachinePlatform`)**, **Windows Hipervizör Platformu (`HypervisorPlatform`)** ve **Bellek Bütünlüğü (HVCI)** seçeneklerini kapatın veya yönetici PowerShell'de `bcdedit /set hypervisorlaunchtype off` çalıştırıp bilgisayarı yeniden başlatın.
- Emülatörü her zaman uygulama penceresinden temizce kapatın.

**Yapılmaması Gerekenler:**
- **`aehd.sys` v2.2** ile **Hyper-V / `VirtualMachinePlatform` / `HypervisorPlatform` / Bellek Bütünlüğü (HVCI)** aynı anda açılmamalıdır; emülatör donanım hızlandırması çalışmaz veya hata verir.
- Bilgisayarı **Microsoft Temel Görüntü Bağdaştırıcısı** sürücüsüyle bırakmayın (`-gpu host` ve `scrcpy` OpenGL 4.6 başlatılamaz).
- Emülatör açılırken veya anlık görüntü (snapshot) kaydederken süreci Görev Yöneticisi'nden zorla sonlandırmayın (AVD disk görüntüsü bozulabilir).

### Dokümantasyon
- [GitHub Wiki (TR/EN)](https://github.com/edizdar/S26-Virtual-Android-Emulator/wiki)
- [Detaylı Dokümantasyon](docs/DOKUMANTASYON.md)
- [Blog Tanıtım Yazısı](docs/BLOG_TANITIM_YAZISI.md)

---

## English

**S26 Virtual Android Emulator** is an ad-free, lightweight Windows desktop wrapper that runs a real **Samsung Galaxy S26** virtual Android phone with full hardware control and an embedded 60 FPS display.

### Key Features
- **Ad-Free & Lightweight:** Runs the official Android Emulator headless (`-no-window`); closing the window drops RAM and CPU usage back to **0%**.
- **Real Android + Google Play Store:** Full Play Store access, apps, games, and persistent storage.
- **60 FPS Embedded Display:** Uses `scrcpy` with `--render-driver=opengl` and resets stale display overrides on boot for native portrait **1080×2340 @ 420 DPI**.
- **Samsung One UI Navigation Bar:** Persistent `|||` (Recents), `◯` (Home), and `◁` (Back) buttons below the screen.
- **Separate Screenshot Buttons:** Save screenshots to **PC** (`screenshots/`) or directly to the **Phone Gallery** (`Pictures/Screenshots`).
- **Full Control Panel (Turkish UI):**
  - **Tools:** APK install, file push, PC/Phone screenshots, Android locale settings, reconnect screen, Cold Boot.
  - **Hardware (Dropdown Menus):** Screen preset (`S26 FHD+`, `S26 Ultra QHD+`, `HD+`), RAM (2–12 GB), CPU cores (2–8), 60/90/120 Hz, GPU mode, storage (8–64 GB), cameras, Quick Boot.
  - **Location & Network:** Preset cities or custom GPS coordinates, 5G/LTE/3G/2G throttling, incoming call and SMS simulation.
  - **Battery:** Capacity slider (0–100%) and AC charging toggle.

### Requirements
- Windows 10 / 11 (64-bit) with hardware virtualization enabled (Intel VT-x / AMD-V)
- Python 3.10+
- Android SDK (`emulator`, `platform-tools`, `cmdline-tools`, and a Google Play `x86_64` system image)

### Quick Setup & Usage
1. Clone the repository:
   ```bash
   git clone https://github.com/edizdar/S26-Virtual-Android-Emulator.git
   cd S26-Virtual-Android-Emulator
   ```
2. Double-click **`kurulum.bat`** to create `.venv`, install `PySide6`, download portable `scrcpy`, configure the `Samsung_Galaxy_S26` AVD, and launch the app.
3. For daily use, double-click **`Samsung-Galaxy-S26.vbs`** (windowless launcher).

### Moving to a New PC & Backup
1. Clone the repository on the new Windows PC and run **`kurulum.bat`** to automatically set up `.venv`, `PySide6`, `scrcpy`, and a fresh `Samsung_Galaxy_S26` AVD profile.
2. To migrate your existing apps and phone data, make sure the emulator is **completely closed**, then copy these two items to the same path on the new PC:
   - `C:\Users\<username>\.android\avd\Samsung_Galaxy_S26.avd`
   - `C:\Users\<username>\.android\avd\Samsung_Galaxy_S26.ini` *(update the user path inside the `.ini` file if the Windows username changed)*

### Warnings — Do's and Don'ts

**Do:**
- Keep hardware virtualization (**Intel VT-x / AMD-V**) enabled in BIOS/UEFI.
- Keep your GPU drivers updated with **OpenGL 4.6** support (`-gpu host` and `scrcpy` require hardware-accelerated OpenGL).
- If acceleration (`AEHD`) fails, disable **Hyper-V**, **Virtual Machine Platform (`VirtualMachinePlatform`)**, **Windows Hypervisor Platform (`HypervisorPlatform`)**, and **Memory Integrity (HVCI)**, or run `bcdedit /set hypervisorlaunchtype off` in an elevated PowerShell and reboot.
- Always close the emulator cleanly via the app window.

**Don't:**
- Do not enable **Hyper-V / `VirtualMachinePlatform` / `HypervisorPlatform` / Memory Integrity (HVCI)** alongside **`aehd.sys` v2.2** — hardware acceleration will conflict or fail.
- Do not run on **Microsoft Basic Display Adapter** (`-gpu host` and `scrcpy` OpenGL 4.6 require a proper GPU driver).
- Do not force-kill the emulator mid-boot or while saving a snapshot (can corrupt the AVD disk image).

### Documentation
- [GitHub Wiki (TR/EN)](https://github.com/edizdar/S26-Virtual-Android-Emulator/wiki)
- [Detailed Technical Docs (TR)](docs/DOKUMANTASYON.md)

---

## Geliştirici / Developer & License
- **Erol Dizdar** — [https://www.eroldizdar.tr](https://www.eroldizdar.tr)
- GitHub: [https://github.com/edizdar/S26-Virtual-Android-Emulator](https://github.com/edizdar/S26-Virtual-Android-Emulator)
- Licensed under the [MIT License](LICENSE).
