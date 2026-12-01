$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot

Write-Host "[1/4] Python kontrol ediliyor..." -ForegroundColor Cyan
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    $py = Get-Command py -ErrorAction SilentlyContinue
}
if (-not $py) {
    Write-Host "HATA: Python 3.10+ bulunamadi. Lutfen https://www.python.org/downloads/ adresinden Python kurun." -ForegroundColor Red
    exit 1
}

$venvDir = Join-Path $ProjectRoot ".venv"
if (-not (Test-Path $venvDir)) {
    Write-Host "      Sanal Python ortami (.venv) olusturuluyor..."
    & $py.Source -m venv $venvDir
}

$venvPy = Join-Path $venvDir "Scripts\python.exe"
Write-Host "[2/4] PySide6 ve bagimliliklar yukleniyor..." -ForegroundColor Cyan
& $venvPy -m pip install --upgrade pip --quiet
& $venvPy -m pip install -r (Join-Path $ProjectRoot "requirements.txt")

Write-Host "[3/4] scrcpy goruntu aktarim araci kontrol ediliyor..." -ForegroundColor Cyan
$scrcpyDir = Join-Path $ProjectRoot "tools\scrcpy"
$scrcpyExe = Join-Path $scrcpyDir "scrcpy.exe"
if (-not (Test-Path $scrcpyExe)) {
    New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot "tools") | Out-Null
    $release = Invoke-RestMethod -Uri "https://api.github.com/repos/Genymobile/scrcpy/releases/latest" -Headers @{"User-Agent"="SamsungS26Setup"}
    $asset = $release.assets | Where-Object { $_.name -like "scrcpy-win64-v*.zip" } | Select-Object -First 1
    Write-Host "      Indiriliyor: $($asset.name)..."
    $zipPath = Join-Path $ProjectRoot "tools\scrcpy.zip"
    Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $zipPath
    $tmpDir = Join-Path $ProjectRoot "tools\_scrcpy_tmp"
    if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir }
    Expand-Archive -Path $zipPath -DestinationPath $tmpDir -Force
    $inner = Get-ChildItem $tmpDir -Directory | Select-Object -First 1
    Move-Item -Path $inner.FullName -Destination $scrcpyDir
    Remove-Item -Force $zipPath
    Remove-Item -Recurse -Force $tmpDir
    Write-Host "      scrcpy basariyla kuruldu." -ForegroundColor Green
} else {
    Write-Host "      scrcpy zaten kurulu." -ForegroundColor Green
}

Write-Host "[4/4] Android SDK ve Samsung_Galaxy_S26 profili kontrol ediliyor..." -ForegroundColor Cyan
$sdkRoot = if ($env:ANDROID_HOME -and (Test-Path $env:ANDROID_HOME)) { $env:ANDROID_HOME }
           elseif ($env:ANDROID_SDK_ROOT -and (Test-Path $env:ANDROID_SDK_ROOT)) { $env:ANDROID_SDK_ROOT }
           else { Join-Path $env:LOCALAPPDATA "Android\Sdk" }

$emuExe = Join-Path $sdkRoot "emulator\emulator.exe"
if (-not (Test-Path $emuExe)) {
    Write-Host "UYARI: Android SDK / Emulator bulunamadi ($sdkRoot)." -ForegroundColor Yellow
    Write-Host "       Android Studio veya Android SDK Command-Line Tools kurduktan sonra tekrar calistirin." -ForegroundColor Yellow
    exit 0
}

$avdList = & $emuExe -list-avds 2>$null
if ($avdList -notcontains "Samsung_Galaxy_S26") {
    $sysImgRoot = Join-Path $sdkRoot "system-images"
    $imgMatch = Get-ChildItem $sysImgRoot -Recurse -Depth 3 -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -match "google_apis_playstore\\x86_64$" } |
        Sort-Object FullName -Descending |
        Select-Object -First 1

    $avdMgr = Join-Path $sdkRoot "cmdline-tools\latest\bin\avdmanager.bat"
    if ($imgMatch -and (Test-Path $avdMgr)) {
        $rel = $imgMatch.FullName.Substring($sdkRoot.Length + 1).Replace("\", ";")
        Write-Host "      Samsung_Galaxy_S26 cihazi olusturuluyor ($rel)..."
        $env:ANDROID_HOME = $sdkRoot
        $env:ANDROID_SDK_ROOT = $sdkRoot
        echo no | & $avdMgr create avd --force --name "Samsung_Galaxy_S26" --package $rel --device "pixel_8"
        $cfgPath = Join-Path $env:USERPROFILE ".android\avd\Samsung_Galaxy_S26.avd\config.ini"
        if (Test-Path $cfgPath) {
            $content = Get-Content $cfgPath -Raw
            $replacements = @{
                "PlayStore.enabled=.*"       = "PlayStore.enabled=yes"
                "hw.gpu.enabled=.*"          = "hw.gpu.enabled=yes"
                "hw.keyboard=.*"             = "hw.keyboard=yes"
                "hw.ramSize=.*"              = "hw.ramSize=6144M"
                "hw.cpu.ncore=.*"            = "hw.cpu.ncore=6"
                "hw.lcd.width=.*"            = "hw.lcd.width=1080"
                "hw.lcd.height=.*"           = "hw.lcd.height=2340"
                "hw.lcd.density=.*"          = "hw.lcd.density=420"
                "hw.lcd.vsync=.*"            = "hw.lcd.vsync=120"
                "disk.dataPartition.size=.*" = "disk.dataPartition.size=16G"
                "showDeviceFrame=.*"         = "showDeviceFrame=no"
            }
            foreach ($k in $replacements.Keys) {
                $content = [regex]::Replace($content, $k, $replacements[$k])
            }
            Set-Content -Path $cfgPath -Value $content -Encoding UTF8
        }
        Write-Host "      Samsung_Galaxy_S26 profili hazir!" -ForegroundColor Green
    } else {
        Write-Host "UYARI: Play Store iceren bir x86_64 sistem imaji bulunamadi." -ForegroundColor Yellow
        Write-Host "       Android Studio > SDK Manager uzerinden 'Google Play Intel x86_64 Atom System Image' indirin." -ForegroundColor Yellow
    }
} else {
    Write-Host "      Samsung_Galaxy_S26 profili zaten mevcut." -ForegroundColor Green
}

Write-Host ""
Write-Host "Kurulum tamamlandi! Baslatmak icin Samsung-Galaxy-S26.vbs dosyasina cift tiklayin." -ForegroundColor Green
