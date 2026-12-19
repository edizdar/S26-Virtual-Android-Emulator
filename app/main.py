import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from backend import (
    CITY_PRESETS,
    SCREEN_PRESETS,
    SCREENSHOTS_DIR,
    EmulatorBackend,
)
from screen_widget import ScrcpyScreenWidget

APP_VERSION = "v1.1.0"

DARK_QSS = """
QMainWindow, QWidget {
    background-color: #0B0E14;
    color: #EAEFF7;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
}
QFrame#PhoneBezel {
    background-color: #161A22;
    border: 3px solid #353D4F;
    border-radius: 34px;
}
QFrame#CameraPunch {
    background-color: #07090D;
    border: 2px solid #232A38;
    border-radius: 7px;
}
QFrame#PanelCard {
    background-color: #121620;
    border: 1px solid #222938;
    border-radius: 16px;
}
QLabel#TitleLabel {
    font-size: 18px;
    font-weight: 700;
    color: #FFFFFF;
}
QLabel#SubLabel {
    font-size: 12px;
    color: #8E99AD;
}
QLabel#StatusBadge {
    padding: 4px 10px;
    border-radius: 10px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton {
    background-color: #1C2230;
    color: #EAEFF7;
    border: 1px solid #2B3448;
    border-radius: 10px;
    padding: 8px 12px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #263044;
    border-color: #3D4B66;
}
QPushButton:pressed {
    background-color: #171D29;
}
QPushButton#PrimaryBtn {
    background-color: #2B6EF2;
    border: 1px solid #3E7FF7;
    color: #FFFFFF;
}
QPushButton#PrimaryBtn:hover {
    background-color: #3A7BFF;
}
QPushButton#DangerBtn {
    background-color: #7A232B;
    border: 1px solid #99303A;
    color: #FFFFFF;
}
QPushButton#DangerBtn:hover {
    background-color: #962C36;
}
QPushButton#QuickBtn {
    padding: 7px 6px;
    font-size: 12px;
    border-radius: 9px;
}
QFrame#PhoneNavBar {
    background-color: #0D1017;
    border-top: 1px solid #1E2533;
    border-bottom-left-radius: 22px;
    border-bottom-right-radius: 22px;
}
QPushButton#PhoneNavBtn {
    background-color: transparent;
    color: #C7D0E0;
    border: none;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    padding: 4px 16px;
}
QPushButton#PhoneNavBtn:hover {
    background-color: #1E2536;
    color: #FFFFFF;
}
QPushButton#PhoneNavBtn:pressed {
    background-color: #2B6EF2;
    color: #FFFFFF;
}
QTabWidget::pane {
    border: 1px solid #222938;
    border-radius: 12px;
    background-color: #121620;
    top: -1px;
}
QTabBar::tab {
    background-color: #161B26;
    color: #96A1B5;
    border: 1px solid #222938;
    border-bottom: none;
    border-top-left-radius: 9px;
    border-top-right-radius: 9px;
    padding: 8px 13px;
    margin-right: 3px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #2B6EF2;
    color: #FFFFFF;
    border-color: #2B6EF2;
}
QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {
    background-color: #181E2B;
    color: #FFFFFF;
    border: 1px solid #2C354A;
    border-radius: 8px;
    padding: 6px 10px;
}
QComboBox:hover {
    border-color: #4A7AF5;
    background-color: #1D2536;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid #2C354A;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background-color: #212A3C;
}
QComboBox::down-arrow {
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #D8E2F2;
}
QComboBox QAbstractItemView {
    background-color: #181E2B;
    color: #FFFFFF;
    selection-background-color: #2B6EF2;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #232B3B;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    width: 16px;
    height: 16px;
    margin: -5px 0;
    background: #2B6EF2;
    border-radius: 8px;
}
QCheckBox {
    spacing: 8px;
    color: #DCE3F0;
}
QScrollArea {
    border: none;
    background: transparent;
}
"""


class BootWorker(QThread):
    progress = Signal(str)
    ready = Signal(str)
    failed = Signal(str)

    def __init__(self, backend: EmulatorBackend, cold_boot: bool = False):
        super().__init__()
        self.backend = backend
        self.cold_boot = cold_boot

    def run(self):
        if self.isInterruptionRequested():
            return
        self.progress.emit("Samsung Galaxy S26 başlatılıyor...")
        ok, msg = self.backend.start_emulator(cold_boot=self.cold_boot)
        if not ok:
            if not self.isInterruptionRequested():
                self.failed.emit(msg)
            return

        start = time.time()
        while time.time() - start < 110:
            if self.isInterruptionRequested():
                return
            serial = self.backend.get_running_serial()
            if serial:
                if self.isInterruptionRequested():
                    return
                self.progress.emit("Android sistemi yükleniyor...")
                if self.backend.is_boot_completed(serial):
                    self.backend.set_portrait()
                    if not self.isInterruptionRequested():
                        self.ready.emit(serial)
                    return
            for _ in range(5):
                if self.isInterruptionRequested():
                    return
                time.sleep(0.3)
        if not self.isInterruptionRequested():
            self.failed.emit("Açılış zaman aşımına uğradı. Tekrar deneyin.")


class ActionWorker(QThread):
    finished_msg = Signal(bool, str)
    finished_value = Signal(object)

    def __init__(self, fn, *args):
        super().__init__()
        self.fn = fn
        self.args = args

    def run(self):
        try:
            res = self.fn(*self.args)
            self.finished_value.emit(res)
            if isinstance(res, tuple) and len(res) == 2 and isinstance(res[1], str):
                self.finished_msg.emit(bool(res[0]), str(res[1]))
            else:
                self.finished_msg.emit(True, "")
        except Exception as exc:
            self.finished_msg.emit(False, str(exc))


class SamsungS26Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Samsung Galaxy S26 — Sanal Android Telefon ({APP_VERSION})")

        # Adapt cleanly to user's actual screen working area (DPI-aware)
        avail = QApplication.primaryScreen().availableGeometry()
        win_h = max(620, min(740, avail.height() - 48))
        win_w = max(820, min(920, avail.width() - 80))
        self.portrait_h = max(560, min(680, win_h - 40))
        # Bezel vertical chrome: 12+12 margins + 14 camera + 6+6 spacing + 38 nav bar = 88px
        self.portrait_w = int(round((self.portrait_h - 88) * (1080 / 2340))) + 22
        self.landscape_w = min(560, int(round(win_w * 0.56)))
        self.landscape_h = int(round((self.landscape_w - 22) * (1080 / 2340))) + 88

        self.resize(win_w, win_h)
        self.setMinimumSize(780, 600)
        self.move(
            avail.x() + max(0, (avail.width() - win_w) // 2),
            avail.y() + max(0, (avail.height() - win_h) // 2),
        )

        self.backend = EmulatorBackend()
        self.current_serial = None
        self.is_landscape = False
        self._workers = []
        self._boot_worker = None
        self._ram_busy = False

        self._build_ui()
        self._load_hardware_into_ui()

        # Live RAM monitor timer
        self.ram_timer = QTimer(self)
        self.ram_timer.setInterval(4000)
        self.ram_timer.timeout.connect(self._refresh_ram)
        self.ram_timer.start()

        # Auto-boot on startup
        QTimer.singleShot(300, lambda: self.start_phone(cold_boot=False))

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(18)

        # ---- Left: Samsung Galaxy S26 Phone Frame ----
        phone_col = QVBoxLayout()
        phone_col.setAlignment(Qt.AlignCenter)

        self.phone_bezel = QFrame()
        self.phone_bezel.setObjectName("PhoneBezel")
        self.phone_bezel.setFixedSize(self.portrait_w, self.portrait_h)

        bezel_layout = QVBoxLayout(self.phone_bezel)
        bezel_layout.setContentsMargins(11, 12, 11, 12)
        bezel_layout.setSpacing(6)

        # Top subtle punch-hole camera
        cam_row = QHBoxLayout()
        cam_row.setAlignment(Qt.AlignCenter)
        cam_dot = QFrame()
        cam_dot.setObjectName("CameraPunch")
        cam_dot.setFixedSize(14, 14)
        cam_row.addWidget(cam_dot)
        bezel_layout.addLayout(cam_row)

        self.screen = ScrcpyScreenWidget()
        self.screen.connected.connect(self._on_screen_connected)
        self.screen.disconnected.connect(self._on_screen_disconnected)
        bezel_layout.addWidget(self.screen, 1)

        # Bottom Samsung One UI style virtual navigation bar (Recents - Home - Back)
        nav_bar = QFrame()
        nav_bar.setObjectName("PhoneNavBar")
        nav_bar.setFixedHeight(38)
        nav_layout = QHBoxLayout(nav_bar)
        nav_layout.setContentsMargins(18, 2, 18, 2)
        nav_layout.setSpacing(12)

        for symbol, tip, keycode in (
            ("||| ", "Son Uygulamalar", 187),
            ("◯", "Ana Ekran", 3),
            ("◁", "Geri", 4),
        ):
            nb = QPushButton(symbol.strip())
            nb.setObjectName("PhoneNavBtn")
            nb.setToolTip(tip)
            nb.setCursor(Qt.PointingHandCursor)
            nb.clicked.connect(lambda _=False, kc=keycode: self._send_key_async(kc))
            nav_layout.addWidget(nb)

        bezel_layout.addWidget(nav_bar)

        phone_col.addWidget(self.phone_bezel, alignment=Qt.AlignCenter)
        root.addLayout(phone_col, 0)

        # ---- Right: 100% Turkish Control & Settings Panel ----
        right_col = QVBoxLayout()
        right_col.setSpacing(12)

        # Header Card
        header_card = QFrame()
        header_card.setObjectName("PanelCard")
        hc_layout = QVBoxLayout(header_card)
        hc_layout.setContentsMargins(16, 14, 16, 14)
        hc_layout.setSpacing(8)

        top_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        lbl_title = QLabel("Samsung Galaxy S26")
        lbl_title.setObjectName("TitleLabel")
        self.lbl_ram = QLabel("RAM Kullanımı: Ölçülüyor...")
        self.lbl_ram.setObjectName("SubLabel")
        title_box.addWidget(lbl_title)
        title_box.addWidget(self.lbl_ram)
        top_row.addLayout(title_box)
        top_row.addStretch()

        self.status_badge = QLabel("Başlatılıyor")
        self.status_badge.setObjectName("StatusBadge")
        self._set_badge("Başlatılıyor", "#8A6216", "#FFE2A8")
        top_row.addWidget(self.status_badge)
        hc_layout.addLayout(top_row)

        # Power Start / Stop buttons
        pwr_row = QHBoxLayout()
        self.btn_start = QPushButton("▶  Başlat")
        self.btn_start.setObjectName("PrimaryBtn")
        self.btn_start.clicked.connect(lambda: self.start_phone(cold_boot=False))

        self.btn_stop = QPushButton("■  Kapat")
        self.btn_stop.setObjectName("DangerBtn")
        self.btn_stop.clicked.connect(self.stop_phone)

        pwr_row.addWidget(self.btn_start)
        pwr_row.addWidget(self.btn_stop)
        hc_layout.addLayout(pwr_row)
        right_col.addWidget(header_card)

        # Quick Phone Buttons Card
        quick_card = QFrame()
        quick_card.setObjectName("PanelCard")
        qc_layout = QGridLayout(quick_card)
        qc_layout.setContentsMargins(12, 12, 12, 12)
        qc_layout.setSpacing(8)

        quick_buttons = [
            ("⏻ Güç / Kilit", lambda: self._send_key_async(26)),
            ("🔊 Ses Aç", lambda: self._send_key_async(24)),
            ("🔉 Ses Kıs", lambda: self._send_key_async(25)),
            ("🔄 Döndür", self._on_rotate),
            ("💻 PC'ye SS", self._on_screenshot),
            ("📱 Telefona SS", self._on_screenshot_phone),
            ("◀ Geri", lambda: self._send_key_async(4)),
            ("● Ana Ekran", lambda: self._send_key_async(3)),
        ]
        for idx, (text, handler) in enumerate(quick_buttons):
            b = QPushButton(text)
            b.setObjectName("QuickBtn")
            b.clicked.connect(handler)
            qc_layout.addWidget(b, idx // 4, idx % 4)
        right_col.addWidget(quick_card)

        # Tabbed Settings Panel (100% Turkish)
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_tools_tab(), "Araçlar")
        self.tabs.addTab(self._build_hardware_tab(), "Donanım")
        self.tabs.addTab(self._build_location_network_tab(), "Konum && Ağ")
        self.tabs.addTab(self._build_battery_tab(), "Batarya")
        right_col.addWidget(self.tabs, 1)

        # Toast / Feedback Bar
        self.feedback_lbl = QLabel("Hazır.")
        self.feedback_lbl.setStyleSheet(
            "background-color: #121620; border: 1px solid #222938; border-radius: 10px; "
            "padding: 9px 12px; color: #AFC0DC; font-size: 12px;"
        )
        right_col.addWidget(self.feedback_lbl)

        # Developer Credit Footer
        credit_lbl = QLabel(
            f'{APP_VERSION} &nbsp;•&nbsp; Geliştirici: <b>Erol Dizdar</b> &nbsp;•&nbsp; '
            '<a href="https://www.eroldizdar.tr" style="color:#5B9BFF; text-decoration:none;">'
            'www.eroldizdar.tr</a>'
        )
        credit_lbl.setOpenExternalLinks(True)
        credit_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        credit_lbl.setStyleSheet("color: #7A869E; font-size: 11px; padding-right: 4px;")
        right_col.addWidget(credit_lbl)

        root.addLayout(right_col, 1)

    def _build_tools_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)

        btn_apk = QPushButton("📦  APK Uygulama / Oyun Yükle")
        btn_apk.setObjectName("PrimaryBtn")
        btn_apk.clicked.connect(self._on_install_apk)

        btn_file = QPushButton("📁  Bilgisayardan Telefona Dosya Gönder")
        btn_file.clicked.connect(self._on_push_file)

        btn_shots = QPushButton("🖼  PC Ekran Görüntüleri Klasörünü Aç")
        btn_shots.clicked.connect(self._on_open_screenshots)

        ss_row = QHBoxLayout()
        btn_ss_pc = QPushButton("💻  PC'ye Ekran Görüntüsü")
        btn_ss_pc.clicked.connect(self._on_screenshot)
        btn_ss_phone = QPushButton("📱  Telefona Ekran Görüntüsü")
        btn_ss_phone.clicked.connect(self._on_screenshot_phone)
        ss_row.addWidget(btn_ss_pc)
        ss_row.addWidget(btn_ss_phone)

        btn_lang = QPushButton("🌐  Telefon Dil Ayarlarını Aç (Türkçe)")
        btn_lang.clicked.connect(self._on_open_lang)

        btn_reattach = QPushButton("🔌  Ekranı Yeniden Bağla")
        btn_reattach.clicked.connect(self._on_reattach_screen)

        btn_cold = QPushButton("♻  Temiz Yeniden Başlat (Cold Boot)")
        btn_cold.clicked.connect(lambda: self.start_phone(cold_boot=True))

        lay.addWidget(btn_apk)
        lay.addWidget(btn_file)
        lay.addLayout(ss_row)
        for b in (btn_shots, btn_lang, btn_reattach, btn_cold):
            lay.addWidget(b)

        tip = QLabel(
            "İpucu: Pencereyi kapattığınızda telefon otomatik olarak kaydedilir ve "
            "arka plandaki RAM/CPU kullanımı tamamen %0'a düşer."
        )
        tip.setWordWrap(True)
        tip.setObjectName("SubLabel")
        lay.addWidget(tip)
        lay.addStretch()
        return w

    def _build_hardware_tab(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        form = QFormLayout(inner)
        form.setContentsMargins(14, 14, 14, 14)
        form.setSpacing(10)

        self.cb_screen = QComboBox()
        self.cb_screen.addItems(list(SCREEN_PRESETS.keys()))
        form.addRow("Ekran Profili:", self.cb_screen)

        self.cb_ram = QComboBox()
        for gb in (2, 3, 4, 6, 8, 10, 12):
            self.cb_ram.addItem(f"{gb} GB", gb)
        form.addRow("RAM Bellek:", self.cb_ram)

        self.cb_cpu = QComboBox()
        for cores in (2, 4, 6, 8):
            self.cb_cpu.addItem(f"{cores} Çekirdek", cores)
        form.addRow("İşlemci (CPU):", self.cb_cpu)

        self.cb_hz = QComboBox()
        self.cb_hz.addItems(["60 Hz", "90 Hz", "120 Hz"])
        form.addRow("Yenileme Hızı:", self.cb_hz)

        self.cb_gpu = QComboBox()
        self.cb_gpu.addItem("Ekran Kartı (Host — En Hızlı)", "host")
        self.cb_gpu.addItem("Otomatik", "auto")
        self.cb_gpu.addItem("Yazılım (Uyumluluk Modu)", "swiftshader_indirect")
        form.addRow("GPU Hızlandırma:", self.cb_gpu)

        self.cb_storage = QComboBox()
        for gb in (8, 16, 24, 32, 64):
            self.cb_storage.addItem(f"{gb} GB", gb)
        form.addRow("Dahili Depolama:", self.cb_storage)

        self.cb_cam_back = QComboBox()
        self.cb_cam_back.addItem("Sanal Sahne", "virtualscene")
        self.cb_cam_back.addItem("Bilgisayar Kamerası (Webcam)", "webcam0")
        self.cb_cam_back.addItem("Öykünülmüş (Emulated)", "emulated")
        form.addRow("Arka Kamera:", self.cb_cam_back)

        self.cb_cam_front = QComboBox()
        self.cb_cam_front.addItem("Öykünülmüş (Emulated)", "emulated")
        self.cb_cam_front.addItem("Bilgisayar Kamerası (Webcam)", "webcam0")
        self.cb_cam_front.addItem("Kapalı", "none")
        form.addRow("Ön Kamera:", self.cb_cam_front)

        self.chk_fastboot = QCheckBox("Hızlı Açılış (Quick Boot) aktif olsun")
        form.addRow("", self.chk_fastboot)

        btn_save_restart = QPushButton("💾  Ayarları Kaydet ve Yeniden Başlat")
        btn_save_restart.setObjectName("PrimaryBtn")
        btn_save_restart.clicked.connect(self._on_save_hardware)
        form.addRow(btn_save_restart)

        scroll.setWidget(inner)
        return scroll

    def _build_location_network_tab(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)

        # GPS Section
        gps_title = QLabel("Konum (GPS) Değiştirici")
        gps_title.setStyleSheet("font-weight: 700; color: #FFFFFF;")
        lay.addWidget(gps_title)

        self.cb_city = QComboBox()
        self.cb_city.addItems(list(CITY_PRESETS.keys()))
        self.cb_city.currentTextChanged.connect(self._on_city_changed)
        lay.addWidget(self.cb_city)

        coord_row = QHBoxLayout()
        self.sp_lat = QDoubleSpinBox()
        self.sp_lat.setRange(-90.0, 90.0)
        self.sp_lat.setDecimals(5)
        self.sp_lat.setPrefix("Enlem: ")
        self.sp_lat.setValue(41.0082)

        self.sp_lon = QDoubleSpinBox()
        self.sp_lon.setRange(-180.0, 180.0)
        self.sp_lon.setDecimals(5)
        self.sp_lon.setPrefix("Boylam: ")
        self.sp_lon.setValue(28.9784)

        coord_row.addWidget(self.sp_lat)
        coord_row.addWidget(self.sp_lon)
        lay.addLayout(coord_row)

        btn_gps = QPushButton("📍  Konumu Telefona Uygula")
        btn_gps.setObjectName("PrimaryBtn")
        btn_gps.clicked.connect(self._on_apply_gps)
        lay.addWidget(btn_gps)

        # Network Speed Section
        net_title = QLabel("Mobil Ağ Hızı")
        net_title.setStyleSheet("font-weight: 700; color: #FFFFFF; margin-top: 6px;")
        lay.addWidget(net_title)

        net_row = QHBoxLayout()
        self.cb_net = QComboBox()
        self.cb_net.addItem("Tam Hız (5G / Wi-Fi)", "full")
        self.cb_net.addItem("4G / LTE", "lte")
        self.cb_net.addItem("3G (UMTS)", "umts")
        self.cb_net.addItem("2G (EDGE)", "edge")
        btn_net = QPushButton("Uygula")
        btn_net.clicked.connect(self._on_apply_network)
        net_row.addWidget(self.cb_net, 1)
        net_row.addWidget(btn_net)
        lay.addLayout(net_row)

        # Call & SMS Simulation
        tel_title = QLabel("Gelen Arama ve SMS Simülasyonu")
        tel_title.setStyleSheet("font-weight: 700; color: #FFFFFF; margin-top: 6px;")
        lay.addWidget(tel_title)

        self.txt_phone = QLineEdit("05551234567")
        self.txt_phone.setPlaceholderText("Telefon numarası")
        lay.addWidget(self.txt_phone)

        call_row = QHBoxLayout()
        btn_call = QPushButton("📞  Ara")
        btn_call.clicked.connect(
            lambda: self._run_async(self.backend.simulate_call, self.txt_phone.text())
        )
        btn_end = QPushButton("✖  Aramayı Bitir")
        btn_end.clicked.connect(
            lambda: self._run_async(self.backend.end_call, self.txt_phone.text())
        )
        call_row.addWidget(btn_call)
        call_row.addWidget(btn_end)
        lay.addLayout(call_row)

        self.txt_sms = QLineEdit()
        self.txt_sms.setPlaceholderText("Sahte SMS metni yazın...")
        lay.addWidget(self.txt_sms)

        btn_sms = QPushButton("💬  SMS Gönder")
        btn_sms.clicked.connect(
            lambda: self._run_async(
                self.backend.simulate_sms, self.txt_phone.text(), self.txt_sms.text()
            )
        )
        lay.addWidget(btn_sms)
        lay.addStretch()

        scroll.setWidget(inner)
        return scroll

    def _build_battery_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(12)

        self.lbl_bat = QLabel("Pil Seviyesi: %85")
        self.lbl_bat.setStyleSheet("font-weight: 700; font-size: 14px; color: #FFFFFF;")
        lay.addWidget(self.lbl_bat)

        self.sld_bat = QSlider(Qt.Horizontal)
        self.sld_bat.setRange(0, 100)
        self.sld_bat.setValue(85)
        self.sld_bat.valueChanged.connect(
            lambda v: self.lbl_bat.setText(f"Pil Seviyesi: %{v}")
        )
        lay.addWidget(self.sld_bat)

        self.chk_charging = QCheckBox("Şarj Kablosu Takılı (Şarj Oluyor)")
        self.chk_charging.setChecked(True)
        lay.addWidget(self.chk_charging)

        btn_bat = QPushButton("🔋  Batarya Ayarını Uygula")
        btn_bat.setObjectName("PrimaryBtn")
        btn_bat.clicked.connect(
            lambda: self._run_async(
                self.backend.set_battery,
                self.sld_bat.value(),
                self.chk_charging.isChecked(),
            )
        )
        lay.addWidget(btn_bat)
        lay.addStretch()
        return w

    # ---- Helpers & State ----
    def _set_badge(self, text: str, bg: str, fg: str):
        self.status_badge.setText(text)
        self.status_badge.setStyleSheet(
            f"background-color: {bg}; color: {fg}; padding: 4px 10px; "
            f"border-radius: 10px; font-size: 12px; font-weight: 600;"
        )

    def _set_feedback(self, msg: str, ok: bool = True):
        color = "#9CE2B0" if ok else "#FF9EA6"
        self.feedback_lbl.setStyleSheet(
            f"background-color: #121620; border: 1px solid #222938; border-radius: 10px; "
            f"padding: 9px 12px; color: {color}; font-size: 12px;"
        )
        self.feedback_lbl.setText(msg)

    def _load_hardware_into_ui(self):
        hw = self.backend.get_hardware_settings()
        idx = self.cb_screen.findText(str(hw["screen_preset"]))
        if idx >= 0:
            self.cb_screen.setCurrentIndex(idx)
        ram_idx = self.cb_ram.findData(int(hw["ram_gb"]))
        self.cb_ram.setCurrentIndex(ram_idx if ram_idx >= 0 else 3)
        cpu_idx = self.cb_cpu.findData(int(hw["cpu_cores"]))
        self.cb_cpu.setCurrentIndex(cpu_idx if cpu_idx >= 0 else 2)

        hz_text = f"{hw['vsync']} Hz"
        hz_idx = self.cb_hz.findText(hz_text)
        self.cb_hz.setCurrentIndex(hz_idx if hz_idx >= 0 else 2)

        gpu_idx = self.cb_gpu.findData(hw["gpu_mode"])
        self.cb_gpu.setCurrentIndex(gpu_idx if gpu_idx >= 0 else 0)

        st_idx = self.cb_storage.findData(int(hw["storage_gb"]))
        self.cb_storage.setCurrentIndex(st_idx if st_idx >= 0 else 1)

        cb_idx = self.cb_cam_back.findData(hw["camera_back"])
        self.cb_cam_back.setCurrentIndex(cb_idx if cb_idx >= 0 else 0)

        cf_idx = self.cb_cam_front.findData(hw["camera_front"])
        self.cb_cam_front.setCurrentIndex(cf_idx if cf_idx >= 0 else 0)

        self.chk_fastboot.setChecked(bool(hw["fast_boot"]))

    def _run_async(self, fn, *args, on_value=None, show_feedback=True):
        worker = ActionWorker(fn, *args)
        if show_feedback:
            worker.finished_msg.connect(
                lambda ok, msg: self._set_feedback(msg, ok) if msg else None
            )
        if on_value is not None:
            worker.finished_value.connect(on_value)
        worker.finished.connect(lambda w=worker: self._cleanup_worker(w))
        self._workers.append(worker)
        worker.start()
        return worker

    def _cleanup_worker(self, w):
        if w in self._workers:
            self._workers.remove(w)
        if w is self._boot_worker:
            self._boot_worker = None
        w.deleteLater()

    def _cancel_boot_worker(self):
        bw = self._boot_worker
        if bw is not None and bw.isRunning():
            bw.requestInterruption()
            bw.wait(3000)
        self._boot_worker = None

    def _send_key_async(self, keycode: int):
        self._run_async(self.backend.send_key, keycode, show_feedback=False)

    # ---- Phone Lifecycle ----
    def start_phone(self, cold_boot: bool = False):
        self._cancel_boot_worker()
        self.screen.detach()
        self._set_badge("Başlatılıyor", "#8A6216", "#FFE2A8")
        self.screen.set_status_text("Samsung Galaxy S26\nBaşlatılıyor...")
        self._set_feedback("Sanal telefon başlatılıyor, lütfen bekleyin...")

        worker = BootWorker(self.backend, cold_boot=cold_boot)
        worker.progress.connect(lambda txt: self.screen.set_status_text(txt))
        worker.ready.connect(self._on_boot_ready)
        worker.failed.connect(self._on_boot_failed)
        worker.finished.connect(lambda w=worker: self._cleanup_worker(w))
        self._boot_worker = worker
        self._workers.append(worker)
        worker.start()

    def _on_boot_ready(self, serial: str):
        self.current_serial = serial
        self.is_landscape = False
        self.phone_bezel.setFixedSize(self.portrait_w, self.portrait_h)
        self._set_feedback("Android açıldı, ekran bağlanıyor...")
        self.screen.attach(serial)

    def _on_boot_failed(self, err: str):
        self._set_badge("Hata", "#7A232B", "#FFD0D4")
        self.screen.set_status_text(f"Başlatılamadı:\n{err}")
        self._set_feedback(err, ok=False)

    def _on_screen_connected(self):
        self._set_badge("Çalışıyor", "#166534", "#BBF7D0")
        self._set_feedback("Samsung Galaxy S26 hazır ve bağlı.")

    def _on_screen_disconnected(self, reason: str):
        self._set_feedback(f"Ekran bağlantısı: {reason}", ok=False)
        self._run_async(
            self.backend.get_running_serial,
            on_value=lambda serial: self._set_badge("Kapalı", "#2D3442", "#B0B9C9")
            if serial is None
            else None,
            show_feedback=False,
        )

    def stop_phone(self):
        self._cancel_boot_worker()
        self.screen.detach()
        self.current_serial = None
        self.screen.set_status_text("Samsung Galaxy S26\nKapalı")
        self._set_badge("Kapalı", "#2D3442", "#B0B9C9")
        self._set_feedback("Telefon kapatılıyor...")
        self._run_async(self.backend.stop_emulator)

    def _refresh_ram(self):
        if self._ram_busy:
            return
        self._ram_busy = True

        def _on_ram(mb):
            self._ram_busy = False
            if isinstance(mb, int) and mb > 0:
                self.lbl_ram.setText(f"Anlık RAM Kullanımı: {mb / 1024:.2f} GB ({mb} MB)")
            else:
                self.lbl_ram.setText("Anlık RAM Kullanımı: 0 MB (Kapalı)")

        self._run_async(self.backend.get_ram_usage_mb, on_value=_on_ram, show_feedback=False)

    # ---- Button Actions ----
    def _on_rotate(self):
        def _after_rotate(res):
            if not (isinstance(res, tuple) and len(res) == 2):
                return
            ok, landscape = res
            if ok:
                self.is_landscape = landscape
                if landscape:
                    self.phone_bezel.setFixedSize(self.landscape_w, self.landscape_h)
                else:
                    self.phone_bezel.setFixedSize(self.portrait_w, self.portrait_h)
                self._set_feedback("Ekran döndürüldü: " + ("Yatay" if landscape else "Dikey"))

        self._run_async(self.backend.toggle_rotation, on_value=_after_rotate, show_feedback=False)

    def _on_screenshot(self):
        self._set_feedback("Bilgisayara ekran görüntüsü alınıyor...")
        self._run_async(self.backend.take_screenshot)

    def _on_screenshot_phone(self):
        self._set_feedback("Telefon galerisine ekran görüntüsü alınıyor...")
        self._run_async(self.backend.take_screenshot_phone)

    def _on_install_apk(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "APK Dosyası Seç", "", "Android Paketi (*.apk)"
        )
        if path:
            self._set_feedback("APK yükleniyor, lütfen bekleyin...")
            self._run_async(self.backend.install_apk, path)

    def _on_push_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Gönderilecek Dosyayı Seç", "")
        if path:
            self._set_feedback("Dosya telefona gönderiliyor...")
            self._run_async(self.backend.push_file, path)

    def _on_open_screenshots(self):
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(str(SCREENSHOTS_DIR))

    def _on_open_lang(self):
        self._run_async(self.backend.open_android_language_settings)

    def _on_reattach_screen(self):
        def _after_check(serial):
            if serial:
                self.current_serial = serial
                self.screen.attach(serial)
            else:
                self._set_feedback("Bağlı çalışan cihaz bulunamadı.", ok=False)

        self._run_async(self.backend.get_running_serial, on_value=_after_check, show_feedback=False)

    def _on_save_hardware(self):
        hz_val = int(self.cb_hz.currentText().split()[0])
        settings = {
            "screen_preset": self.cb_screen.currentText(),
            "ram_gb": self.cb_ram.currentData(),
            "cpu_cores": self.cb_cpu.currentData(),
            "vsync": hz_val,
            "gpu_mode": self.cb_gpu.currentData(),
            "storage_gb": self.cb_storage.currentData(),
            "camera_back": self.cb_cam_back.currentData(),
            "camera_front": self.cb_cam_front.currentData(),
            "fast_boot": self.chk_fastboot.isChecked(),
        }
        self._cancel_boot_worker()
        self.screen.detach()
        self._set_badge("Yeniden Başlatılıyor", "#8A6216", "#FFE2A8")
        self._set_feedback("Telefon kapatılıp donanım ayarları kaydediliyor...")

        def _stop_and_save():
            # Stop emulator before writing config.ini so shutdown cannot overwrite it
            self.backend.stop_emulator()
            return self.backend.save_hardware_settings(settings)

        def _after_save(saved):
            if saved:
                self._set_feedback("Donanım ayarları kaydedildi, telefon yeniden başlatılıyor...")
                self.start_phone(cold_boot=True)
            else:
                self._set_badge("Hata", "#7A232B", "#FFD0D4")
                self._set_feedback("Ayarlar kaydedilemedi!", ok=False)

        self._run_async(_stop_and_save, on_value=_after_save, show_feedback=False)

    def _on_city_changed(self, city_name: str):
        if city_name in CITY_PRESETS:
            lat, lon = CITY_PRESETS[city_name]
            self.sp_lat.setValue(lat)
            self.sp_lon.setValue(lon)

    def _on_apply_gps(self):
        self._run_async(self.backend.set_gps, self.sp_lat.value(), self.sp_lon.value())

    def _on_apply_network(self):
        self._run_async(self.backend.set_network_speed, self.cb_net.currentData())

    def closeEvent(self, event):
        self.ram_timer.stop()
        self._cancel_boot_worker()
        for w in list(self._workers):
            if w.isRunning():
                w.requestInterruption()
                w.wait(2000)
        self.screen.detach()
        self.backend.stop_emulator()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_QSS)
    win = SamsungS26Window()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
