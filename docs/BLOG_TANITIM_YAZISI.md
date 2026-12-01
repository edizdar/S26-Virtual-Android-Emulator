# Blog Tanıtım Yazısı — eroldizdar.tr

> **Önerilen Başlık:** Windows'ta %100 Türkçe, Reklamsız Samsung Galaxy S26 Sanal Android Telefon Geliştirdim (Açık Kaynak)  
> **URL Önerisi:** `https://www.eroldizdar.tr/s26-virtual-android-turkce-sanal-telefon`  
> **Meta Açıklama:** Windows bilgisayarınızda reklamsız, %100 Türkçe arayüzlü ve tam donanım kontrollü gerçek bir Samsung Galaxy S26 sanal Android telefon çalıştırın. Açık kaynak kodları ve kurulum rehberi.  
> **Etiketler:** Android Emülatör, Samsung Galaxy S26, PySide6, Python, scrcpy, Açık Kaynak, Windows, Türkçe Android

---

Bilgisayarda Android uygulamalarını, oyunları veya geliştirdiğimiz mobil projeleri çalıştırmak istediğimizde genelde iki seçenekle karşılaşıyoruz: Ya reklam dolu ve arka planda sistemi yoran ticari emülatörler ya da geliştiricilere hitap eden, arayüzü tamamen İngilizce olan resmi Android Emulator.

Ben de bu iki dünyanın en iyi yanlarını birleştiren, **tamamen Türkçe, reklamsız, hafif ve gerçek bir Samsung Galaxy S26 deneyimi sunan** açık kaynaklı bir masaüstü uygulaması geliştirdim: **S26 Virtual Android**.

## Neyi Farklı Yapıyor?

S26 Virtual Android, arka planda resmi Android sanallaştırma motorunu (AEHD + Host GPU hızlandırma ile) tamamen görünmez (`-no-window`) şekilde çalıştırır. Google'ın İngilizce penceresini ve yan çubuğunu hiç görmezsiniz. Bunun yerine ekranda yalnızca **Samsung Galaxy S26** çerçevesi içinde gecikmesiz **60 FPS** gerçek Android ekranı ve sağında **%100 Türkçe** bir kontrol paneli açılır.

Üstelik pencereyi kapattığınız anda tüm sanal makine durumunu kaydederek kapanır; arka planda gizli servis veya reklam süreci bırakmaz (**%0 RAM ve %0 CPU**).

## Öne Çıkan Özellikler

- **Gerçek Android + Google Play Store:** WhatsApp, Instagram, YouTube, mobil oyunlar ve geliştirme/test araçları tıpkı fiziksel bir telefonda olduğu gibi çalışır ve tüm verileriniz kalıcı olarak saklanır.
- **Samsung One UI Alt Sanal Tuşlar:** Ekranın hemen altında klasik Samsung düzeninde (`|||` Son Uygulamalar, `◯` Ana Ekran, `◁` Geri) her zaman erişilebilir sanal tuşlar yer alır.
- **DPI Uyumlu Dinamik Çerçeve:** Dizüstü veya masaüstü ekranınızın çözünürlüğüne ve ölçeklemesine göre pencere otomatik boyutlanır; dikey ve yatay döndürme desteklidir.
- **Tamamen Türkçe Donanım Yönetimi:**
  - Ekran profilleri: *Galaxy S26 (FHD+ 1080×2340)*, *Galaxy S26 Ultra (QHD+ 1440×3120)* veya düşük donanımlar için *Hafif Mod (HD+)*
  - RAM (2–12 GB), CPU çekirdek sayısı (2–8), 60/90/120 Hz yenileme hızı, GPU hızlandırma, depolama ve bilgisayar kamerasını (webcam) telefona bağlama
- **Geliştiriciler ve Test Kullanıcıları İçin Canlı Simülasyonlar:**
  - Tek tıkla şehir seçerek (İstanbul, Ankara, İzmir, Londra, New York vb.) veya koordinatla **GPS konumu değiştirme**
  - **5G / LTE / 3G / 2G** ağ hızı simülasyonu
  - **Gelen arama ve sahte SMS** gönderme
  - **Pil yüzdesi ve şarj durumu** kontrolü
- **Pratik Araçlar:** Tek tıkla APK kurma, bilgisayardan telefona dosya gönderme, tek tıkla ekran görüntüsü alma ve canlı RAM takibi.

## Nasıl Kurulur?

Projeyi herkesin 2 dakikada kurabilmesi için tamamen taşınabilir ve otomatik kurulumlu hale getirdim:

1. GitHub deposunu indirin:  
   👉 **[https://github.com/edizdar/S26-Virtual-Android-Emulator](https://github.com/edizdar/S26-Virtual-Android-Emulator)**
2. Klasör içindeki **`kurulum.bat`** dosyasına çift tıklayın. (Gerekli Python kütüphanelerini, `scrcpy` görüntü aktarım aracını ve `Samsung_Galaxy_S26` profilini otomatik hazırlayıp uygulamayı başlatır.)
3. Sonraki tüm kullanımlarda **`Samsung-Galaxy-S26.vbs`** dosyasına çift tıklayarak doğrudan açabilirsiniz.

## Açık Kaynak ve Katkı

Uygulama **Python (PySide6 / Qt 6)** ile geliştirildi ve **MIT Lisansı** ile tamamen açık kaynak olarak GitHub'da yayınlandı. Kaynak kodları inceleyebilir, kendi ihtiyaçlarınıza göre özelleştirebilir veya yeni özellik önerileriyle projeye katkıda bulunabilirsiniz.

Projeyi beğendiyseniz GitHub üzerinden yıldız (⭐) bırakmayı ve görüşlerinizi yorumlarda paylaşmayı unutmayın!

- **GitHub Deposu:** [https://github.com/edizdar/S26-Virtual-Android-Emulator](https://github.com/edizdar/S26-Virtual-Android-Emulator)
- **Geliştirici:** Erol Dizdar — [https://www.eroldizdar.tr](https://www.eroldizdar.tr)
