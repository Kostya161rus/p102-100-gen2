@echo off
chcp 65001 >nul
net session >nul 2>&1 || (echo Запустите от имени администратора. & pause & exit /b 1)
if not exist "C:\p102\start_all.vbs" (echo Сначала выполните: python C:\p102\build_all.py & pause & exit /b 1)

echo [1/3] Реестр, только P102...
powershell -NoProfile -Command "$b='HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}'; Get-ChildItem $b -ErrorAction SilentlyContinue | Where-Object { $_.PSChildName -match '^\d{4}$' -and (Get-ItemProperty $_.PSPath).MatchingDeviceId -match 'dev_1b07' } | ForEach-Object { Set-ItemProperty $_.PSPath -Name RMPcieLinkSpeed -Value 2 -Type DWord; 'OK ' + $_.PSChildName }"

echo [2/3] Автозапуск...
schtasks /Create /TN "P102Gen2-Watchdogs" /TR "wscript.exe //nologo //B C:\p102\start_all.vbs" /SC ONLOGON /RL HIGHEST /RU "%USERNAME%" /IT /F

echo [3/3] Экономия PCI Express выключается...
powercfg /setacvalueindex SCHEME_CURRENT SUB_PCIEXPRESS ASPM 0
powercfg /setactive SCHEME_CURRENT
echo Готово. Перезагрузите ПК.
pause
