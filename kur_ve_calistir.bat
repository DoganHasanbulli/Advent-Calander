@echo off
chcp 65001 >nul
title Piksel Advent Takvimi
cd /d "%~dp0"

set "PY="
where py >nul 2>nul && set "PY=py"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)

if not defined PY (
    echo.
    echo [HATA] Bilgisayarinda Python bulunamadi.
    echo.
    echo 1. Acilan sayfadan Python'u indir ve kur.
    echo 2. Kurulumda en altaki "Add python.exe to PATH" kutusunu ISARETLE.
    echo 3. Kurulum bitince bu dosyaya tekrar cift tikla.
    echo.
    start https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python bulundu: %PY%
echo pygame kontrol ediliyor / kuruluyor...
%PY% -m pip install --upgrade pip >nul 2>nul
%PY% -m pip install pygame
if errorlevel 1 (
    echo.
    echo [HATA] pygame kurulamadi. Internet baglantini kontrol edip tekrar dene.
    pause
    exit /b 1
)

echo.
echo Takvim aciliyor...
%PY% advent_takvimi.py
if errorlevel 1 (
    echo.
    echo [HATA] Program bir hata ile kapandi. Yukaridaki mesaji kontrol et.
    pause
)
