import ctypes
import os
import subprocess
from typing import Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QWindow
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from backend import CREATE_NO_WINDOW, SCRCPY_EXE, SDK_ROOT

user32 = ctypes.windll.user32

SCRCPY_WINDOW_TITLE = "Samsung_S26_Embedded_View"


class ScrcpyScreenWidget(QWidget):
    connected = Signal()
    disconnected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #050608; border-radius: 18px;")
        self.scrcpy_proc: Optional[subprocess.Popen] = None
        self.container: Optional[QWidget] = None
        self._embed_attempts = 0

        self._embed_timer = QTimer(self)
        self._embed_timer.setInterval(200)
        self._embed_timer.timeout.connect(self._try_embed_window)

        self._watch_timer = QTimer(self)
        self._watch_timer.setInterval(1500)
        self._watch_timer.timeout.connect(self._check_alive)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self.status_label = QLabel("Samsung Galaxy S26\nBaşlatılıyor...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(
            "color: #9BA5B7; font-size: 14px; font-weight: 500; background: transparent;"
        )
        self._layout.addWidget(self.status_label)

    def set_status_text(self, text: str):
        self.status_label.setText(text)
        self.status_label.setVisible(True)

    def attach(self, serial: str):
        self.detach()
        if not SCRCPY_EXE.exists():
            self.set_status_text("Hata: scrcpy.exe bulunamadı.")
            self.disconnected.emit("scrcpy.exe bulunamadı.")
            return

        self.set_status_text("Ekran bağlanıyor...")
        env = os.environ.copy()
        env["ANDROID_HOME"] = str(SDK_ROOT)
        env["ANDROID_SDK_ROOT"] = str(SDK_ROOT)
        env["ADB"] = str(SDK_ROOT / "platform-tools" / "adb.exe")

        args = [
            str(SCRCPY_EXE),
            "--serial",
            serial,
            "--window-title",
            SCRCPY_WINDOW_TITLE,
            "--window-borderless",
            "--no-audio",
            "--stay-awake",
            "--max-fps",
            "60",
            "--video-bit-rate",
            "12M",
            "--keyboard=sdk",
        ]

        try:
            self.scrcpy_proc = subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
                env=env,
            )
            self._embed_attempts = 0
            self._embed_timer.start()
        except Exception as exc:
            self.set_status_text(f"Ekran bağlantı hatası:\n{exc}")
            self.disconnected.emit(str(exc))

    def _try_embed_window(self):
        self._embed_attempts += 1
        if self.scrcpy_proc and self.scrcpy_proc.poll() is not None:
            self._embed_timer.stop()
            self.set_status_text("Ekran bağlantısı kesildi.\n'Ekranı Yeniden Bağla' deneyin.")
            self.disconnected.emit("scrcpy sonlandı.")
            return

        hwnd = user32.FindWindowW(None, SCRCPY_WINDOW_TITLE)
        if hwnd:
            self._embed_timer.stop()
            foreign = QWindow.fromWinId(hwnd)
            self.container = QWidget.createWindowContainer(foreign, self)
            self.container.setFocusPolicy(Qt.StrongFocus)
            self.status_label.setVisible(False)
            self._layout.addWidget(self.container)
            self._watch_timer.start()
            self.connected.emit()
        elif self._embed_attempts > 75:  # 15 seconds
            self._embed_timer.stop()
            self.set_status_text("Ekran penceresi zaman aşımına uğradı.\n'Ekranı Yeniden Bağla' deneyin.")
            self.disconnected.emit("Zaman aşımı")

    def _check_alive(self):
        if self.scrcpy_proc and self.scrcpy_proc.poll() is not None:
            self._watch_timer.stop()
            self._clear_container()
            self.set_status_text("Telefon bağlantısı kapandı.")
            self.disconnected.emit("Bağlantı kapandı")

    def _clear_container(self):
        if self.container is not None:
            self._layout.removeWidget(self.container)
            self.container.deleteLater()
            self.container = None

    def detach(self):
        self._embed_timer.stop()
        self._watch_timer.stop()
        self._clear_container()
        if self.scrcpy_proc:
            if self.scrcpy_proc.poll() is None:
                try:
                    self.scrcpy_proc.terminate()
                    self.scrcpy_proc.wait(timeout=3)
                except Exception:
                    try:
                        self.scrcpy_proc.kill()
                    except Exception:
                        pass
            self.scrcpy_proc = None
        self.status_label.setVisible(True)
