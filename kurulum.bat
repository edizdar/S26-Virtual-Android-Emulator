@echo off
chcp 65001 >nul
title Samsung Galaxy S26 - Kurulum Sihirbazi
echo ==================================================
echo   Samsung Galaxy S26 Sanal Telefon - Kurulum
echo ==================================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup.ps1"
if %errorlevel% neq 0 (
    echo.
    echo [HATA] Kurulum sirasinda bir sorun olustu.
    pause
    exit /b 1
)
echo.
echo Samsung Galaxy S26 baslatiliyor...
wscript.exe "%~dp0Samsung-Galaxy-S26.vbs"
timeout /t 2 >nul
exit /b 0
