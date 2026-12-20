import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "ugc_tracker.py")
OUTPUT = os.path.join(ROOT, "build", "version_info.txt")


def read_constant(text, name):
    match = re.search(rf'^{name}\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if not match:
        raise SystemExit(f"{name} nao encontrado em ugc_tracker.py")
    return match.group(1)


def main():
    with open(SOURCE, encoding="utf-8") as f:
        text = f.read()

    name = read_constant(text, "APP_NAME")
    version = read_constant(text, "APP_VERSION")

    parts = [int(p) for p in re.findall(r"\d+", version)][:4]
    parts += [0] * (4 - len(parts))
    numbers = ", ".join(str(p) for p in parts)
    dotted = ".".join(str(p) for p in parts)

    content = f"""VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=({numbers}),
    prodvers=({numbers}),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable('041604B0', [
        StringStruct('CompanyName', '45s'),
        StringStruct('FileDescription', '{name} - tracks your Roblox UGC sales'),
        StringStruct('FileVersion', '{dotted}'),
        StringStruct('InternalName', '{name}'),
        StringStruct('LegalCopyright', 'Copyright (c) 2026 45s - MIT License'),
        StringStruct('OriginalFilename', '{name}.exe'),
        StringStruct('ProductName', '{name}'),
        StringStruct('ProductVersion', '{version}'),
        StringStruct('Comments', 'https://github.com/marcorpkz/UGC-Tracker')
      ])
    ]),
    VarFileInfo([VarStruct('Translation', [0x0416, 1200])])
  ]
)
"""

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"{OUTPUT} ({name} {version})")


if __name__ == "__main__":
    main()
