import ctypes
import os
import subprocess
from typing import Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QWindow
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from backend import CREATE_NO_WINDOW, PROJECT_ROOT, SCRCPY_EXE, SDK_ROOT

user32 = ctypes.windll.user32
user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
user32.FindWindowW.restype = ctypes.c_void_p

# Unique per app process so two app instances never collide on window title or log
_PID = os.getpid()
SCRCPY_WINDOW_TITLE = f"Samsung_S26_Embedded_View_{_PID}"
LOG_DIR = PROJECT_ROOT / "logs"
SCRCPY_LOG = LOG_DIR / f"scrcpy_{_PID}.log"


class ScrcpyScreenWidget(QWidget):
    connected = Signal()
    disconnected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #050608; border-radius: 18px;")
        self.scrcpy_proc: Optional[subprocess.Popen] = None
        self.container: Optional[QWidget] = None
        self._log_fh = None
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

    def _close_log(self):
        if self._log_fh is not None:
            try:
                self._log_fh.close()
            except Exception:
                pass
            self._log_fh = None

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
            "--window-x",
            "-4000",
            "--window-y",
            "-4000",
            "--render-driver=opengl",
            "--no-audio",
            "--stay-awake",
            "--max-fps",
            "60",
            "--video-bit-rate",
            "12M",
            "--keyboard=sdk",
        ]

        try:
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            self._log_fh = open(SCRCPY_LOG, "w", encoding="utf-8", errors="replace")
            self.scrcpy_proc = subprocess.Popen(
                args,
                stdout=self._log_fh,
                stderr=subprocess.STDOUT,
                creationflags=CREATE_NO_WINDOW,
                env=env,
            )
            self._embed_attempts = 0
            self._embed_timer.start()
        except Exception as exc:
            self._close_log()
            self.set_status_text(f"Ekran bağlantı hatası:\n{exc}")
            self.disconnected.emit(str(exc))

    def _scrcpy_ready(self) -> bool:
        """scrcpy logs 'Texture:' once renderer + first frame texture exist.
        Reparenting the SDL window before that point crashes scrcpy."""
        try:
            return "Texture" in SCRCPY_LOG.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return False

    def _try_embed_window(self):
        self._embed_attempts += 1
        if self.scrcpy_proc and self.scrcpy_proc.poll() is not None:
            rc = self.scrcpy_proc.returncode
            self.detach()
            self.set_status_text("Ekran bağlantısı kesildi.\n'Ekranı Yeniden Bağla' deneyin.")
            self.disconnected.emit(f"scrcpy sonlandı (kod {rc}).")
            return

        hwnd = user32.FindWindowW(None, SCRCPY_WINDOW_TITLE)
        if hwnd and self._scrcpy_ready():
            self._embed_timer.stop()
            foreign = QWindow.fromWinId(int(hwnd))
            self.container = QWidget.createWindowContainer(foreign, self)
            self.container.setFocusPolicy(Qt.StrongFocus)
            self.status_label.setVisible(False)
            self._layout.addWidget(self.container)
            self._watch_timer.start()
            self.connected.emit()
        elif self._embed_attempts > 125:  # 25 seconds
            self.detach()
            self.set_status_text("Ekran penceresi zaman aşımına uğradı.\n'Ekranı Yeniden Bağla' deneyin.")
            self.disconnected.emit("Zaman aşımı")

    def _check_alive(self):
        if self.scrcpy_proc and self.scrcpy_proc.poll() is not None:
            rc = self.scrcpy_proc.returncode
            self.detach()
            self.set_status_text("Telefon bağlantısı kapandı.")
            self.disconnected.emit(f"Bağlantı kapandı (kod {rc})")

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
        self._close_log()
        self.status_label.setVisible(True)
