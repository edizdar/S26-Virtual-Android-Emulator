# PROJE HAFIZASI — S26 Virtual Android Emulator
Son güncelleme: 2026-12-20 | Sürüm: v1.1.0 | Branch: main

## 1. Amaç
Windows 10/11 üzerinde reklamsız, %100 Türkçe arayüzlü ve tam donanım kontrollü gerçek bir **Samsung Galaxy S26** sanal Android telefon çalıştırmak. Google'ın İngilizce emülatör penceresini gizleyip `scrcpy` görüntüsünü Samsung çerçevesi içine gömer. Geliştirici: Erol Dizdar (`https://www.eroldizdar.tr`).

## 2. Teknoloji ve Çalıştırma
- Teknoloji: Python 3.10+, PySide6 (Qt 6), portable `scrcpy` (v5.0.1, `tools/scrcpy/`), resmi Android Emulator (headless `-no-window`, AEHD/Host GPU), ADB.
- Kurulum (yeni makine): `kurulum.bat` (otomatik `.venv`, `PySide6`, `scrcpy`, `Samsung_Galaxy_S26` AVD).
- Çalıştır: `Samsung-Galaxy-S26.vbs` (konsolsuz başlatıcı) veya `.venv\Scripts\python.exe app\main.py`.
- Sözdizimi kontrolü: `.venv\Scripts\python.exe -m py_compile app\backend.py app\screen_widget.py app\main.py`.

## 3. Dosya Haritası
| Dosya / Klasör | Görevi |
|---|---|
| `app/main.py` | PySide6 (Qt 6) ana pencere, `APP_VERSION`, Samsung çerçevesi, alt sanal tuşlar, 4 sekmeli Türkçe panel, `BootWorker` ve `ActionWorker`. |
| `app/backend.py` | AVD `config.ini` atomik okuma/yazma, headless emülatör yaşam döngüsü, ADB, `set_portrait()`, GPS/batarya/ağ/GSM/SMS ve ekran görüntüsü komutları. |
| `app/screen_widget.py` | `scrcpy` sürecini başlatma, `Texture:` hazır olana kadar bekleme ve 64-bit güvenli `QWindow.fromWinId` gömme bileşeni. |
| `kurulum.bat` / `scripts/setup.ps1` | Taşınabilir `.venv`, `PySide6`, `scrcpy` ve `Samsung_Galaxy_S26` profil kurulum sihirbazı. |
| `Samsung-Galaxy-S26.vbs` | `.venv\Scripts\pythonw.exe` ile konsolsuz tek tıkla başlatıcı. |
| `docs/DOKUMANTASYON.md` | Detaylı teknik ve kullanım dokümantasyonu (TR). |
| `docs/BLOG_TANITIM_YAZISI.md` | Blog tanıtım yazısı taslağı. |
| `docs/assets/` | README ve Wiki ekran görüntüleri (`screenshot-main.png`, `screenshot-donanim.png`). |
| `requirements.txt`, `LICENSE`, `.gitignore` | `PySide6>=6.6.0`, MIT Lisansı (Erol Dizdar), yerel klasör hariç tutmaları (`.venv/`, `tools/`, `screenshots/`, `logs/`). |

## 4. Alınan Kritik Kararlar
- Headless emülatör (`-no-window`) + `scrcpy --render-driver=opengl` — Google'ın İngilizce penceresini gizlemek ve Qt gömme sonrası D3D11 çökmesini önlemek için.
- Ekran dışında (`-4000,-4000`) başlatıp logda `Texture` görünene kadar gömmeyi beklemek — SDL penceresi erken reparent edilince oluşan yarış durumu çökmesini önlemek için.
- Açılışta `wm size reset` ve `wm density reset` — Android 16 snapshot'ında kalan `1920x1080` override'ını temizleyip dikey `1080x2340 @ 420 DPI` görüntüyü korumak için.
- RAM/CPU/Depolama için `QComboBox` açılır menüler — koyu temada silik kalan `QSpinBox` oklarını ortadan kaldırmak için.
- PC ve Telefon Galerisi için ayrı ekran görüntüsü butonları — kullanıcı deneyimi için.
- GitHub repo adı: `edizdar/S26-Virtual-Android-Emulator` (SEO için).

## 5. Mevcut Durum
- Tamamlanan: `v1.1.0` hazır; `scrcpy` gömme çökmesi, 64-bit `HWND` kesilmesi, `QThread` çakışma/kapanış yarışları, yetim `qemu` temizliği (`taskkill /T /F /PID`), atomik `config.ini` yazımı, SMS `\r\n` ve telefon sanitization, asenkron `adb`/`tasklist` RAM kontrolü, `1080x2340` dikey görüntü düzeltmesi, ayrı PC/Telefon SS butonları, açılır menüler, çift dilli TR/EN README ve GitHub Wiki yayını.
- Yarım kalan: Yok.

## 6. Bilinen Sorunlar ve Yapılacaklar
- [ ] Yatay (`landscape`) modda ana pencere genişliği otomatik artırılabilir (dar ekranlarda sağ panel sıkışmaması için).
- [ ] İsteğe bağlı: GitHub Release'lere taşınabilir/kurulabilir `.exe` paketi eklenmesi `[DOĞRULANACAK]`.

## 7. Dikkat Edilecek Kurallar
- `screen_widget.py`: `user32.FindWindowW.restype = ctypes.c_void_p` asla kaldırılmamalı (64-bit Windows `HWND` kesilir).
- `screen_widget.py`: `SCRCPY_WINDOW_TITLE` ve `SCRCPY_LOG` PID bazlı kalmalı; `Texture` satırı görülmeden `QWindow.fromWinId` çağrılmamalı.
- `backend.py`: `config.ini` yazılmadan önce emülatör durdurulmalı ve `tempfile` + `os.replace()` kullanılmalı.
- `backend.py`: SMS metninden `\r`/`\n` temizliği ve `_sanitize_phone()` korunmalı (telnet komut enjeksiyonu riski).
- `main.py`: GUI iş parçacığında senkron `adb` veya PowerShell çağrılmamalı; tümü `ActionWorker` üzerinden yürütülmeli.
- Kodlarda asla kişisel sabit yol (`C:\Users\...`, `D:\Projeler\...`) kullanılmamalı; dinamik `PROJECT_ROOT` / `ANDROID_HOME` korunmalı.
- GitHub'a push, tag ve release yalnızca kullanıcı açıkça istediğinde (`github` skill kuralı) yapılmalı.
