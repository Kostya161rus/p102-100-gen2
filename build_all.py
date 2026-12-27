import os, re, shutil, subprocess, sys

ROOT = r"C:\p102"
SRC = ROOT + r"\p104-unlock-v3-main\src\P104Gen2x4.cs"
BAK = SRC + ".bak"
BIN = ROOT + r"\p104-unlock-v3-main\P104-2.0x16-v1.2\bin"
EXE = BIN + r"\P102Gen2.exe"
VBS = ROOT + r"\start_all.vbs"
CSC = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
BUS = 'System.Environment.GetEnvironmentVariable("P102_BUS")'

# 1. Адреса всех P102 (по ID устройства, а не по названию)
out = subprocess.check_output(["nvidia-smi", "--query-gpu=pci.device_id,pci.bus_id",
                               "--format=csv,noheader"], text=True)
buses = [int(b.split(":")[1], 16) for d, b in
         (line.split(", ") for line in out.strip().splitlines())
         if d.upper().startswith("0X1B07")]
if not buses:
    sys.exit("P102 не найдены")
print("Найдены P102 на шинах:", buses)

if not os.path.exists(BAK):
    shutil.copy2(SRC, BAK)
with open(BAK, encoding="utf-8-sig") as f:
    text = f.read()
text = text.replace("1B87", "1B07").replace("1b87", "1b07")

# 2. Поиск только той карты, чья шина задана в P102_BUS
start = text.find("static bool FindP104")
if start < 0:
    sys.exit("Не найден FindP104: автор изменил код")
depth, i = 0, text.find("{", start)
while True:
    depth += {"{": 1, "}": -1}.get(text[i], 0)
    if depth == 0:
        break
    i += 1
method = '''static bool FindP104(out byte bus, out byte dev, out byte fun)
    {
        bus = dev = fun = 0;
        int n;
        if (!int.TryParse(''' + BUS + ''', out n)) return false;
        uint id = PciRead((byte)n, 0, 0, 0x00);
        if ((id & 0xFFFF) != VENDOR_NV || ((id >> 16) & 0xFFFF) != DEVICE_P104) return false;
        bus = (byte)n;
        return true;
    }'''
text = text[:start] + method + text[i + 1:]

# 3. У каждой карты свой Mutex и своя папка логов
literal = re.compile(r'@?"[^"\n]*(?:ProgramData[^"\n]*P104Gen2x4|P104Gen2x4Session)[^"\n]*"|"P104Gen2x4"')
lines = []
for line in text.split("\n"):
    if literal.search(line):
        line = line.replace("const string", "static readonly string")
        line = literal.sub(lambda m: "(" + m.group(0) + ' + "_" + ' + BUS + ")", line)
        print("изменено:", line.strip())
    lines.append(line)

# 4. Сборка; исходник потом возвращается как был
try:
    with open(SRC, "w", encoding="utf-8-sig") as f:
        f.write("\n".join(lines))
    r = subprocess.run([CSC, "/nologo", "/optimize+", "/target:exe", "/platform:x64",
                        "/codepage:65001", "/out:" + EXE, SRC])
finally:
    shutil.copy2(BAK, SRC)
if r.returncode:
    sys.exit("Ошибка сборки, пришлите текст выше")

# 5. Скрипт запуска: по процессу на карту
vbs = ['Set sh = CreateObject("WScript.Shell")', f'sh.CurrentDirectory = "{BIN}"']
for b in buses:
    vbs += [f'sh.Environment("PROCESS")("P102_BUS") = "{b}"',
            f'sh.Run """{EXE}""", 0, False', "WScript.Sleep 3000"]
with open(VBS, "w", encoding="ascii", newline="\r\n") as f:
    f.write("\n".join(vbs) + "\n")
print("ГОТОВО:", EXE, VBS)
