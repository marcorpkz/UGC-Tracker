"""Gera o '<App> Setup.exe' com o Inno Setup (ISCC) a partir de installer.iss.

Uso: python tools/build_installer.py
Precisa do dist/<App>.exe ja criado (rode build.bat antes) e do Inno Setup 6
instalado (ISCC.exe). Instaladores do Inno sao muito menos sinalizados por
antivirus do que o antigo instalador feito em PyInstaller.
"""
import os
import re
import sys
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
ISS = os.path.join(ROOT, "installer.iss")


def const(text, name, default=None):
    m = re.search(rf'^{name}\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if m:
        return m.group(1)
    if default is not None:
        return default
    raise SystemExit(f"{name} nao encontrado")


def find_iscc():
    hit = shutil.which("ISCC") or shutil.which("iscc")
    if hit:
        return hit
    candidates = [
        os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                     "Inno Setup 6", "ISCC.exe"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"),
                     "Inno Setup 6", "ISCC.exe"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""),
                     "Programs", "Inno Setup 6", "ISCC.exe"),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    raise SystemExit(
        "ISCC.exe nao encontrado. Instale o Inno Setup 6 "
        "(https://jrsoftware.org/isdl.php) e tente de novo.")


def main():
    core_py = os.path.join(ROOT, "ugc_core.py")
    text = open(core_py, encoding="utf-8").read()
    name = const(text, "APP_NAME")
    version = const(text, "APP_VERSION")

    app_exe = os.path.join(DIST, f"{name}.exe")
    if not os.path.exists(app_exe):
        raise SystemExit(f"dist/{name}.exe nao existe. Rode build.bat primeiro.")

    iscc = find_iscc()
    print(">", iscc, f"/DMyVersion={version}", ISS)
    subprocess.run([iscc, f"/DMyVersion={version}", ISS], check=True, cwd=ROOT)

    setup = os.path.join(DIST, f"{name} Setup.exe")
    if os.path.exists(setup):
        print("\nOK:", setup, f"({os.path.getsize(setup) / 1024 / 1024:.1f} MB)")
    else:
        raise SystemExit("Setup.exe nao foi gerado.")


if __name__ == "__main__":
    main()
