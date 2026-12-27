# P102-100: PCIe Gen2 x4 в Windows

Сборщик одной программы, которая включает и удерживает PCIe 2.0 на картах
NVIDIA P102-100 (10DE:1B07): по одному процессу на каждую карту.

**Обязательно скачайте также [skbskhud/p104-unlock-v3](https://github.com/skbskhud/p104-unlock-v3).**
Его код и драйверы здесь не распространяются.

## Проверено
Один ПК: Windows 10, драйвер 582.78 (патченый), GTX 1080 Ti + P102-100.
На двух P102: ~0.76 -> ~1.5 GiB/s (замер прежней сборкой из двух программ).
Единая программа запускалась на трёх P102 (3 процесса), скорость на трёх
картах:
## ===================== RESTART: C:\p102_release\test-psie.py ====================
## [0] NVIDIA GeForce GTX 1080 Ti H2D:  11.42 GiB/s | D2H:  12.29 GiB/s
## [1] NVIDIA P102-100           H2D:   1.52 GiB/s | D2H:   1.56 GiB/s
## [2] NVIDIA P102-100           H2D:   1.48 GiB/s | D2H:   1.56 GiB/s
## [3] NVIDIA P102-100           H2D:   1.48 GiB/s | D2H:   1.56 GiB/s

## Внимание
Программа пишет в регистры карты через уязвимые драйверы ядра
(WinRing0 / ThrottleStop). Антивирус или античит могут их блокировать.
Всё на ваш риск. Перед установкой создайте точку восстановления.

## Установка (строго по порядку)
1. Нужны: Python и патченый драйвер NVIDIA с поддержкой P102.
2. Распакуйте этот релиз в `C:\p102`.
3. Скачайте p104-unlock-v3 (Code -> Download ZIP) и распакуйте так, чтобы был файл
   `C:\p102\p104-unlock-v3-main\src\P104Gen2x4.cs`
   и папка `C:\p102\p104-unlock-v3-main\P104-2.0x16-v1.2\bin\drivers`.
4. В cmd: `python C:\p102\build_all.py` (должно быть слово ГОТОВО).
5. `C:\p102\install.bat` -> "Запуск от имени администратора".
6. Панель управления NVIDIA -> Управление параметрами 3D -> Режим управления
   электропитанием -> "Предпочтителен режим максимальной производительности".
7. Перезагрузите ПК, подождите 1 минуту.
8. Проверка (нужен PyTorch с CUDA): `python C:\p102\test-psie.py`
   Около 1.5 GiB/s = Gen2, около 0.75 = Gen1.

Добавили или переставили карту: `taskkill /F /IM P102Gen2.exe`, затем шаги 4, 5, 7.

## Важно
- `RMPcieLinkSpeed` ставится только картам P102. На 1080 Ti он снизил скорость до ~3 GiB/s.
- `nvidia-smi` может показывать Gen1 при рабочем Gen2: верьте замеру.
- Ширина остаётся x4. Gen3 карта не объявляет.

## Удаление (cmd от администратора)
`schtasks /Delete /TN "P102Gen2-Watchdogs" /F`, `taskkill /F /IM P102Gen2.exe`.
В PowerShell от администратора:
```
$b='HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}'
Get-ChildItem $b -ErrorAction SilentlyContinue | Where-Object { $_.PSChildName -match '^\d{4}$' -and (Get-ItemProperty $_.PSPath).MatchingDeviceId -match 'dev_1b07' } | ForEach-Object { Remove-ItemProperty $_.PSPath -Name RMPcieLinkSpeed -ErrorAction SilentlyContinue }
```
Затем перезагрузка.

## Для помощи нейросети
Вставьте в ИИ весь этот файл и напишите: «Веди меня по установке по одному шагу,
жди ответа или скриншота, не выдумывай команды и файлы».
