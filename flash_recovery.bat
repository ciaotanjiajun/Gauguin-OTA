@echo off
setlocal
cd /d "%~dp0"
set "IMG=lineage-24.0-20261111-microG-gauguin-mod-recovery.img"
set "ZIP=lineage-24.0-20261111-microG-gauguin-mod-ota.zip"
set "ADB=adb"
set "FB=fastboot"
where adb >nul 2>nul || (
  if exist "C:\Program Files\UotanToolbox\Bin\platform-tools\adb.exe" (
    set "ADB=C:\Program Files\UotanToolbox\Bin\platform-tools\adb.exe"
    set "FB=C:\Program Files\UotanToolbox\Bin\platform-tools\fastboot.exe"
  )
)
if not exist "%IMG%" (
  echo %IMG% not found in %CD%, downloading from GitHub...
  curl.exe -L --fail -o "%IMG%" "https://github.com/ciaotanjiajun/gauguin-ota/releases/download/ota-20261111/lineage-24.0-20261111-microG-gauguin-mod-recovery.img"
)
if not exist "%ZIP%" (
  echo %ZIP% not found in %CD%, downloading from GitHub...
  curl.exe -L --fail -o "%ZIP%" "https://github.com/ciaotanjiajun/gauguin-ota/releases/download/ota-20261111/lineage-24.0-20261111-microG-gauguin-mod-ota.zip"
)
echo [1/4] Reboot to bootloader and flash MOD recovery...
"%ADB%" reboot bootloader
"%FB%" flash recovery "%IMG%"
if errorlevel 1 goto fail
"%FB%" reboot recovery
echo [2/4] On phone: Apply update -> Apply from ADB
pause
"%ADB%" sideload "%ZIP%"
if errorlevel 1 goto fail
echo [3/4] Done. Choose Reboot system now on the phone.
echo Do NOT wipe data.
pause
exit /b 0
:fail
echo FAILED. Check USB driver, bootloader unlock, and device connection.
pause
exit /b 1
