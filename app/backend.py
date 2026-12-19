import csv
import io
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = PROJECT_ROOT / "tools"
_LOCAL_SCRCPY = TOOLS_DIR / "scrcpy" / "scrcpy.exe"
SCRCPY_EXE = _LOCAL_SCRCPY if _LOCAL_SCRCPY.exists() else Path(shutil.which("scrcpy") or _LOCAL_SCRCPY)
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"


def _detect_sdk_root() -> Path:
    for var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        val = os.environ.get(var)
        if val and Path(val).exists():
            return Path(val)
    return Path(os.environ.get("LOCALAPPDATA", "")) / "Android" / "Sdk"


SDK_ROOT = _detect_sdk_root()
EMULATOR_EXE = SDK_ROOT / "emulator" / "emulator.exe"
ADB_EXE = SDK_ROOT / "platform-tools" / "adb.exe"

AVD_NAME = os.environ.get("S26_AVD_NAME", "Samsung_Galaxy_S26")
_AVD_HOME = Path(os.environ.get("ANDROID_AVD_HOME", Path.home() / ".android" / "avd"))
AVD_DIR = _AVD_HOME / f"{AVD_NAME}.avd"
CONFIG_INI = AVD_DIR / "config.ini"

CREATE_NO_WINDOW = 0x08000000

SCREEN_PRESETS = {
    "Samsung Galaxy S26 (FHD+ 1080x2340)": (1080, 2340, 420),
    "Samsung Galaxy S26 Ultra (QHD+ 1440x3120)": (1440, 3120, 520),
    "Hafif Mod (HD+ 720x1560)": (720, 1560, 320),
}

CITY_PRESETS = {
    "İstanbul, Türkiye": (41.0082, 28.9784),
    "Ankara, Türkiye": (39.9334, 32.8597),
    "İzmir, Türkiye": (38.4237, 27.1428),
    "Antalya, Türkiye": (36.8969, 30.7133),
    "Londra, İngiltere": (51.5074, -0.1278),
    "New York, ABD": (40.7128, -74.0060),
    "Tokyo, Japonya": (35.6762, 139.6503),
}


def _run_hidden(cmd, timeout=20) -> Tuple[int, str]:
    try:
        env = os.environ.copy()
        env["ANDROID_HOME"] = str(SDK_ROOT)
        env["ANDROID_SDK_ROOT"] = str(SDK_ROOT)
        res = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
            env=env,
        )
        return res.returncode, res.stdout.strip()
    except subprocess.TimeoutExpired:
        return -1, "İşlem zaman aşımına uğradı."
    except Exception as exc:
        return -1, str(exc)


def _safe_int(val: str, default: int) -> int:
    try:
        return int(val.strip())
    except (ValueError, AttributeError):
        return default


def _sanitize_phone(phone_number: str) -> str:
    cleaned = re.sub(r"[^0-9+]", "", phone_number or "")
    if re.fullmatch(r"\+?\d+", cleaned):
        return cleaned
    return "05551234567"


class EmulatorBackend:
    def __init__(self):
        self.emulator_proc: Optional[subprocess.Popen] = None
        self._proc_lock = threading.Lock()
        self._cached_serial: Optional[str] = None
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    # ---- Config INI ----
    def read_config(self) -> Dict[str, str]:
        data: Dict[str, str] = {}
        if not CONFIG_INI.exists():
            return data
        for line in CONFIG_INI.read_text(encoding="utf-8", errors="replace").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip()
        return data

    def update_config(self, updates: Dict[str, str]) -> bool:
        if not CONFIG_INI.exists():
            return False
        lines = CONFIG_INI.read_text(encoding="utf-8", errors="replace").splitlines()
        updated_keys = set(updates.keys())
        written = set()
        new_lines = []
        for line in lines:
            if "=" in line and not line.strip().startswith("#"):
                k = line.split("=", 1)[0].strip()
                if k in updated_keys:
                    if k not in written:
                        new_lines.append(f"{k}={updates[k]}")
                        written.add(k)
                    # Drop duplicate occurrences of updated keys
                    continue
            new_lines.append(line)
        for k, v in updates.items():
            if k not in written:
                new_lines.append(f"{k}={v}")

        # Atomic write via temp file + os.replace
        fd, tmp_path = tempfile.mkstemp(dir=str(AVD_DIR), prefix="config_", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(new_lines) + "\n")
            os.replace(tmp_path, CONFIG_INI)
            return True
        except Exception:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            return False

    def get_hardware_settings(self) -> Dict[str, object]:
        cfg = self.read_config()
        ram_raw = cfg.get("hw.ramSize", "6144M").strip().upper()
        ram_gb = 6
        m_ram = re.match(r"^(\d+(?:\.\d+)?)\s*([GM])?", ram_raw)
        if m_ram:
            num = float(m_ram.group(1))
            unit = m_ram.group(2) or "M"
            ram_gb = max(2, round(num if unit == "G" else num / 1024))

        width = _safe_int(cfg.get("hw.lcd.width", "1080"), 1080)
        height = _safe_int(cfg.get("hw.lcd.height", "2340"), 2340)
        preset_name = "Samsung Galaxy S26 (FHD+ 1080x2340)"
        for name, (w, h, _) in SCREEN_PRESETS.items():
            if w == width and h == height:
                preset_name = name
                break

        storage_raw = cfg.get("disk.dataPartition.size", "16G").strip().upper()
        storage_gb = 16
        m_st = re.match(r"^(\d+)\s*([GM])?", storage_raw)
        if m_st:
            val = int(m_st.group(1))
            unit = m_st.group(2) or "G"
            storage_gb = max(8, val // 1024 if unit == "M" else val)

        return {
            "ram_gb": ram_gb,
            "cpu_cores": _safe_int(cfg.get("hw.cpu.ncore", "6"), 6),
            "screen_preset": preset_name,
            "vsync": _safe_int(cfg.get("hw.lcd.vsync", "120"), 120),
            "gpu_mode": cfg.get("hw.gpu.mode", "auto"),
            "storage_gb": storage_gb,
            "camera_back": cfg.get("hw.camera.back", "virtualscene"),
            "camera_front": cfg.get("hw.camera.front", "emulated"),
            "fast_boot": cfg.get("fastboot.forceFastBoot", "yes").lower() == "yes",
        }

    def save_hardware_settings(self, settings: Dict[str, object]) -> bool:
        w, h, dpi = SCREEN_PRESETS.get(
            str(settings["screen_preset"]), (1080, 2340, 420)
        )
        ram_mb = int(settings["ram_gb"]) * 1024
        updates = {
            "hw.ramSize": f"{ram_mb}M",
            "hw.cpu.ncore": str(int(settings["cpu_cores"])),
            "hw.lcd.width": str(w),
            "hw.lcd.height": str(h),
            "hw.lcd.density": str(dpi),
            "skin.name": f"{w}x{h}",
            "hw.lcd.vsync": str(int(settings["vsync"])),
            "hw.gpu.enabled": "yes",
            "hw.gpu.mode": str(settings["gpu_mode"]),
            "disk.dataPartition.size": f"{int(settings['storage_gb'])}G",
            "hw.camera.back": str(settings["camera_back"]),
            "hw.camera.front": str(settings["camera_front"]),
            "fastboot.forceFastBoot": "yes" if settings["fast_boot"] else "no",
        }
        return self.update_config(updates)

    # ---- Emulator & ADB Lifecycle ----
    def get_running_serial(self) -> Optional[str]:
        code, out = _run_hidden([str(ADB_EXE), "devices"], timeout=8)
        if code != 0:
            self._cached_serial = None
            return None
        candidates = []
        for line in out.splitlines():
            m = re.match(r"^(emulator-\d+)\s+device\b", line.strip())
            if m:
                candidates.append(m.group(1))
        if not candidates:
            self._cached_serial = None
            return None
        if len(candidates) == 1:
            self._cached_serial = candidates[0]
            return candidates[0]
        # Multiple emulators running: match our specific AVD name
        for serial in candidates:
            c2, avd_out = _run_hidden([str(ADB_EXE), "-s", serial, "emu", "avd", "name"], timeout=4)
            if c2 == 0 and AVD_NAME in avd_out.splitlines():
                self._cached_serial = serial
                return serial
        self._cached_serial = None
        return None

    def _active_serial(self) -> Optional[str]:
        return self._cached_serial or self.get_running_serial()

    def is_boot_completed(self, serial: str) -> bool:
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "getprop", "sys.boot_completed"],
            timeout=5,
        )
        return code == 0 and out.strip() == "1"

    def start_emulator(self, cold_boot: bool = False) -> Tuple[bool, str]:
        if not EMULATOR_EXE.exists():
            return False, f"Android Emulator bulunamadı: {EMULATOR_EXE}"
        existing = self.get_running_serial()
        if existing and not cold_boot:
            return True, f"Mevcut cihaz bulundu ({existing})."

        if existing and cold_boot:
            self.stop_emulator()
            time.sleep(2)

        cfg = self.read_config()
        gpu_mode = cfg.get("hw.gpu.mode", "auto")
        gpu_arg = "host" if gpu_mode == "auto" else gpu_mode

        args = [
            str(EMULATOR_EXE),
            "-avd",
            AVD_NAME,
            "-no-window",
            "-gpu",
            gpu_arg,
            "-no-boot-anim",
        ]
        if cold_boot:
            args.append("-no-snapshot-load")

        env = os.environ.copy()
        env["ANDROID_HOME"] = str(SDK_ROOT)
        env["ANDROID_SDK_ROOT"] = str(SDK_ROOT)

        try:
            with self._proc_lock:
                self.emulator_proc = subprocess.Popen(
                    args,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=CREATE_NO_WINDOW,
                    env=env,
                )
            return True, "Samsung Galaxy S26 arka planda başlatıldı."
        except Exception as exc:
            return False, f"Başlatma hatası: {exc}"

    def stop_emulator(self) -> Tuple[bool, str]:
        serial = self.get_running_serial()
        if serial:
            _run_hidden([str(ADB_EXE), "-s", serial, "emu", "kill"], timeout=10)
        self._cached_serial = None

        with self._proc_lock:
            proc = self.emulator_proc
            self.emulator_proc = None

        if proc and proc.poll() is None:
            try:
                proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                # Kill entire process tree (emulator wrapper + qemu-system-x86_64)
                _run_hidden(["taskkill", "/T", "/F", "/PID", str(proc.pid)], timeout=8)
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    pass
        return True, "Sanal telefon kapatıldı."

    def get_ram_usage_mb(self) -> int:
        # Lightweight tasklist check (avoids spawning PowerShell every 4 seconds)
        code, out = _run_hidden(
            ["tasklist", "/FI", "IMAGENAME eq qemu-system-x86_64*", "/FO", "CSV", "/NH"],
            timeout=4,
        )
        if code != 0 or not out:
            return 0
        total_kb = 0
        for row in csv.reader(io.StringIO(out)):
            if len(row) >= 5 and "qemu" in row[0].lower():
                digits = re.sub(r"[^\d]", "", row[4])
                if digits:
                    total_kb += int(digits)
        return round(total_kb / 1024) if total_kb > 0 else 0

    # ---- Live Controls ----
    def send_key(self, keycode: int) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        code, _ = _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "input", "keyevent", str(keycode)],
            timeout=5,
        )
        return (code == 0, "" if code == 0 else "Tuş gönderilemedi.")

    def set_portrait(self) -> bool:
        """Reset display overrides and force portrait so the device matches the app frame."""
        serial = self._active_serial()
        if not serial:
            return False
        _run_hidden([str(ADB_EXE), "-s", serial, "shell", "wm", "size", "reset"], timeout=5)
        _run_hidden([str(ADB_EXE), "-s", serial, "shell", "wm", "density", "reset"], timeout=5)
        _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "settings", "put", "system", "accelerometer_rotation", "0"],
            timeout=5,
        )
        code, _ = _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "settings", "put", "system", "user_rotation", "0"],
            timeout=5,
        )
        return code == 0

    def toggle_rotation(self) -> Tuple[bool, bool]:
        """Toggle between portrait (0) and landscape (1). Returns (ok, is_landscape)."""
        serial = self._active_serial()
        if not serial:
            return False, False
        _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "settings", "put", "system", "accelerometer_rotation", "0"],
            timeout=5,
        )
        _, cur = _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "settings", "get", "system", "user_rotation"],
            timeout=5,
        )
        new_rot = "1" if cur.strip() != "1" else "0"
        code, _ = _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "settings", "put", "system", "user_rotation", new_rot],
            timeout=5,
        )
        return code == 0, new_rot == "1"

    def take_screenshot(self) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        fname = f"Samsung_S26_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        out_path = SCREENSHOTS_DIR / fname
        try:
            proc = subprocess.run(
                [str(ADB_EXE), "-s", serial, "exec-out", "screencap", "-p"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=10,
                creationflags=CREATE_NO_WINDOW,
            )
            if proc.returncode == 0 and proc.stdout:
                out_path.write_bytes(proc.stdout)
                return True, f"PC'ye kaydedildi: {out_path}"
            return False, "PC'ye ekran görüntüsü alınamadı."
        except Exception as exc:
            return False, str(exc)

    def take_screenshot_phone(self) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        fname = f"Samsung_S26_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        remote_dir = "/sdcard/Pictures/Screenshots"
        remote_path = f"{remote_dir}/{fname}"
        _run_hidden([str(ADB_EXE), "-s", serial, "shell", "mkdir", "-p", remote_dir], timeout=6)
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "screencap", "-p", remote_path],
            timeout=10,
        )
        if code == 0:
            _run_hidden(
                [
                    str(ADB_EXE),
                    "-s",
                    serial,
                    "shell",
                    "am",
                    "broadcast",
                    "-a",
                    "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
                    "-d",
                    f"file://{remote_path}",
                ],
                timeout=6,
            )
            return True, f"Telefon Galerisine kaydedildi: {fname}"
        return False, out or "Telefona ekran görüntüsü alınamadı."

    def install_apk(self, apk_path: str) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "install", "-r", apk_path], timeout=120
        )
        if code == 0 and "Success" in out:
            return True, "APK başarıyla kuruldu!"
        return False, out or "APK kurulumu başarısız."

    def push_file(self, local_path: str) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        name = Path(local_path).name
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "push", local_path, f"/sdcard/Download/{name}"],
            timeout=120,
        )
        if code == 0:
            return True, f"Dosya telefona gönderildi: Downloads/{name}"
        return False, out or "Dosya gönderilemedi."

    # ---- Emulator Console Settings (GPS, Battery, Network, GSM) ----
    def set_gps(self, lat: float, lon: float) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "emu", "geo", "fix", f"{lon:.6f}", f"{lat:.6f}"],
            timeout=8,
        )
        if code == 0:
            return True, f"Konum güncellendi: {lat:.4f}, {lon:.4f}"
        return False, out

    def set_battery(self, level: int, charging: bool) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        c1, _ = _run_hidden(
            [str(ADB_EXE), "-s", serial, "emu", "power", "capacity", str(int(level))],
            timeout=6,
        )
        c2, _ = _run_hidden(
            [str(ADB_EXE), "-s", serial, "emu", "power", "ac", "on" if charging else "off"],
            timeout=6,
        )
        if c1 == 0 and c2 == 0:
            durum = "Şarj Oluyor" if charging else "Pil Kullanımında"
            return True, f"Batarya: %{level} ({durum})"
        return False, "Batarya ayarı uygulanamadı."

    def set_network_speed(self, speed_key: str) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "emu", "network", "speed", speed_key],
            timeout=6,
        )
        if code == 0:
            return True, f"Ağ hızı güncellendi: {speed_key.upper()}"
        return False, out

    def simulate_call(self, phone_number: str) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        num = _sanitize_phone(phone_number)
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "emu", "gsm", "call", num], timeout=6
        )
        return (code == 0, f"{num} arıyor..." if code == 0 else out)

    def end_call(self, phone_number: str) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        num = _sanitize_phone(phone_number)
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "emu", "gsm", "cancel", num], timeout=6
        )
        return (code == 0, "Arama sonlandırıldı." if code == 0 else out)

    def simulate_sms(self, phone_number: str, message: str) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Cihaz bağlı değil."
        num = _sanitize_phone(phone_number)
        # Strip CR/LF to prevent emulator telnet console command injection
        msg = re.sub(r"[\r\n]+", " ", message or "").strip() or "Merhaba, bu bir test SMS mesajidir."
        code, out = _run_hidden(
            [str(ADB_EXE), "-s", serial, "emu", "sms", "send", num, msg], timeout=6
        )
        return (code == 0, f"{num} numarasından SMS gönderildi." if code == 0 else out)

    def open_android_language_settings(self) -> Tuple[bool, str]:
        serial = self._active_serial()
        if not serial:
            return False, "Önce telefonu başlatın."
        code, _ = _run_hidden(
            [str(ADB_EXE), "-s", serial, "shell", "am", "start", "-a", "android.settings.LOCALE_SETTINGS"],
            timeout=6,
        )
        return (code == 0, "Telefon dil ayarları açıldı." if code == 0 else "Dil ayarları açılamadı.")
