"""Gera o '<App> Setup.exe' (instalador com interface) e o uninstall.exe.

Uso: python tools/build_installer.py [arquivo_principal.py]
Precisa do dist/<App>.exe já criado (rode build.bat antes).
"""
import os
import re
import sys
import json
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
DIST = os.path.join(ROOT, "dist")
BUILD = os.path.join(ROOT, "build")


def find_main():
    if len(sys.argv) > 1:
        return os.path.join(ROOT, sys.argv[1])
    for cand in ("ugc_tracker.py", "sniper_dashboard.py"):
        p = os.path.join(ROOT, cand)
        if os.path.exists(p):
            return p
    raise SystemExit("arquivo principal nao encontrado")


def const(text, name, default=None):
    m = re.search(rf'^{name}\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if m:
        return m.group(1)
    if default is not None:
        return default
    raise SystemExit(f"{name} nao encontrado")


def main():
    main_py = find_main()
    text = open(main_py, encoding="utf-8").read()
    name = const(text, "APP_NAME")
    version = const(text, "APP_VERSION")
    repo = const(text, "GITHUB_REPO", "")
    accent = const(text, "ACCENT", "") or const(text, "RED", "#2FC896")
    key = re.sub(r"[^A-Za-z0-9]", "", name)

    app_exe = f"{name}.exe"
    if not os.path.exists(os.path.join(DIST, app_exe)):
        raise SystemExit(f"dist/{app_exe} nao existe. Rode build.bat primeiro.")

    os.makedirs(BUILD, exist_ok=True)
    info = {"name": name, "exe": app_exe, "version": version,
            "publisher": "45s", "url": f"https://github.com/{repo}" if repo else "",
            "key": key, "accent": accent}
    info_path = os.path.join(BUILD, "setup_info.json")
    with open(info_path, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)

    icon = os.path.join(ROOT, "assets", "icon.ico")
    logo = os.path.join(ROOT, "assets", "logo.png")
    installer = os.path.join(TOOLS, "installer.py")
    sep = ";"

    def run(args):
        print(">", " ".join(a if " " not in a else f'"{a}"' for a in args))
        subprocess.run(args, check=True)

    # 1) uninstall.exe (leve, sem customtkinter)
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile",
         "--windowed", "--name", "uninstall", "--icon", icon,
         "--add-data", f"{info_path}{sep}.",
         "--exclude-module", "customtkinter", "--exclude-module", "PIL",
         "--exclude-module", "numpy", "--exclude-module", "matplotlib",
         "--distpath", DIST, installer])

    uninstall_exe = os.path.join(DIST, "uninstall.exe")

    # 2) <App> Setup.exe (com o app, o uninstall e os recursos embutidos)
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile",
         "--windowed", "--name", f"{name} Setup", "--icon", icon,
         "--add-data", f"{os.path.join(DIST, app_exe)}{sep}.",
         "--add-data", f"{uninstall_exe}{sep}.",
         "--add-data", f"{info_path}{sep}.",
         "--add-data", f"{icon}{sep}.",
         "--add-data", f"{logo}{sep}.",
         "--collect-data", "customtkinter",
         "--exclude-module", "numpy", "--exclude-module", "matplotlib",
         "--distpath", DIST, installer])

    setup = os.path.join(DIST, f"{name} Setup.exe")
    print("\nOK:", setup,
          f"({os.path.getsize(setup)/1024/1024:.1f} MB)")


if __name__ == "__main__":
    main()
