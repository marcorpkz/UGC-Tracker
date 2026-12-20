"""Instalador/desinstalador genérico dos programas 45s.

Mesmo script vira duas coisas no build:
- "<App> Setup.exe": instala (tem interface), empacota o app e o uninstall.exe.
- "uninstall.exe": roda a desinstalação (sem customtkinter).

O modo é decidido pelo nome do executável (uninstall...) ou pelo argumento --uninstall.
"""
import sys
import os
import json
import shutil
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    import winreg
except ImportError:
    winreg = None

FROZEN = getattr(sys, "frozen", False)
RES = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
EXE_DIR = os.path.dirname(sys.executable) if FROZEN else RES
NO_WINDOW = 0x08000000
DETACHED = 0x08000008


def load_info():
    for base in (EXE_DIR, RES):
        p = os.path.join(base, "setup_info.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    return {"name": "App 45s", "exe": "app.exe", "version": "1.0.0",
            "publisher": "45s", "url": "", "key": "App45s", "accent": "#2FC896"}


INFO = load_info()


def res_path(name):
    return os.path.join(RES, name)


def default_dir():
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "Programs", INFO["name"])


def shell_folder(name):
    if not winreg:
        return os.path.join(os.path.expanduser("~"), name)
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders"
        ) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return os.path.join(os.path.expanduser("~"), name)


def make_shortcut(lnk, target, workdir):
    ps = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('{lnk}');"
        "$s.TargetPath='{t}';$s.WorkingDirectory='{w}';"
        "$s.IconLocation='{t},0';$s.Save()"
    ).format(lnk=lnk, t=target, w=workdir)
    subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                   creationflags=NO_WINDOW, check=False)


def uninstall_key():
    return r"Software\Microsoft\Windows\CurrentVersion\Uninstall\\" + INFO["key"]


def register_uninstall(install_dir, size_kb):
    if not winreg:
        return
    exe = os.path.join(install_dir, INFO["exe"])
    uninst = os.path.join(install_dir, "uninstall.exe")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, uninstall_key()) as k:
        def s(name, val):
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, val)

        def d(name, val):
            winreg.SetValueEx(k, name, 0, winreg.REG_DWORD, val)

        s("DisplayName", INFO["name"])
        s("DisplayVersion", INFO["version"])
        s("Publisher", INFO.get("publisher", "45s"))
        s("DisplayIcon", exe)
        s("InstallLocation", install_dir)
        s("UninstallString", f'"{uninst}"')
        if INFO.get("url"):
            s("URLInfoAbout", INFO["url"])
        d("NoModify", 1)
        d("NoRepair", 1)
        d("EstimatedSize", int(size_kb))


def shortcut_paths():
    desktop = os.path.join(shell_folder("Desktop"), INFO["name"] + ".lnk")
    start = os.path.join(shell_folder("Programs"), INFO["name"] + ".lnk")
    return desktop, start


# ================================ instalar ===================================

def do_install(install_dir, desktop_shortcut, status):
    status("Criando a pasta...")
    os.makedirs(install_dir, exist_ok=True)

    status("Copiando o programa...")
    for name in (INFO["exe"], "uninstall.exe", "setup_info.json"):
        src = res_path(name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(install_dir, name))

    exe = os.path.join(install_dir, INFO["exe"])
    desktop, start = shortcut_paths()

    status("Criando atalhos...")
    make_shortcut(start, exe, install_dir)
    if desktop_shortcut:
        make_shortcut(desktop, exe, install_dir)
    elif os.path.exists(desktop):
        os.remove(desktop)

    status("Registrando...")
    try:
        size_kb = sum(os.path.getsize(os.path.join(install_dir, f))
                      for f in os.listdir(install_dir)) // 1024
    except OSError:
        size_kb = 25000
    register_uninstall(install_dir, size_kb)
    return exe


# =============================== desinstalar =================================

def do_uninstall():
    root = tk.Tk()
    root.withdraw()
    if not messagebox.askyesno(
            INFO["name"],
            f"Deseja desinstalar o {INFO['name']}?\n"
            "Os atalhos e a pasta do programa serão removidos."):
        return

    desktop, start = shortcut_paths()
    for lnk in (desktop, start):
        try:
            if os.path.exists(lnk):
                os.remove(lnk)
        except OSError:
            pass

    if winreg:
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, uninstall_key())
        except OSError:
            pass

    install_dir = EXE_DIR
    messagebox.showinfo(INFO["name"], f"{INFO['name']} desinstalado.")
    # remove a pasta depois que este processo fechar (ele está dentro dela)
    subprocess.Popen(
        ["cmd", "/c", f'ping 127.0.0.1 -n 2 >nul & rmdir /s /q "{install_dir}"'],
        creationflags=DETACHED)
    root.destroy()


# ============================ interface (instalar) ===========================

def run_installer():
    import customtkinter as ctk
    from PIL import Image

    ACCENT = INFO.get("accent", "#2FC896")
    BG = "#0C0E11"
    CARD = "#15181D"
    HAIR = "#272C34"
    TXT = "#ECEDEE"
    DIM = "#7A818A"

    ctk.set_appearance_mode("dark")
    win = ctk.CTk(fg_color=BG)
    win.title(f"Instalar {INFO['name']}")
    win.geometry("520x380")
    win.resizable(False, False)
    ico = res_path("icon.ico")
    if os.path.exists(ico):
        try:
            win.iconbitmap(ico)
        except tk.TclError:
            pass

    head = ctk.CTkFrame(win, fg_color="transparent")
    head.pack(fill="x", padx=28, pady=(26, 10))
    logo = res_path("logo.png")
    if os.path.exists(logo):
        img = ctk.CTkImage(Image.open(logo), size=(64, 64))
        ctk.CTkLabel(head, image=img, text="").pack(side="left", padx=(0, 16))
    txt = ctk.CTkFrame(head, fg_color="transparent")
    txt.pack(side="left", anchor="w")
    ctk.CTkLabel(txt, text=INFO["name"], text_color=TXT,
                 font=("Segoe UI Semibold", 20, "bold")).pack(anchor="w")
    ctk.CTkLabel(txt, text=f"versão {INFO['version']}  ·  por {INFO.get('publisher','45s')}",
                 text_color=DIM, font=("Segoe UI", 12)).pack(anchor="w")

    body = ctk.CTkFrame(win, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=28)

    ctk.CTkLabel(body, text="PASTA DE INSTALAÇÃO", text_color=DIM,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(6, 4))
    path_row = ctk.CTkFrame(body, fg_color="transparent")
    path_row.pack(fill="x")
    path_var = tk.StringVar(value=default_dir())
    entry = ctk.CTkEntry(path_row, textvariable=path_var, height=38, fg_color=CARD,
                         border_color=HAIR, text_color=TXT, font=("Segoe UI", 12))
    entry.pack(side="left", fill="x", expand=True)

    def browse():
        d = filedialog.askdirectory(initialdir=os.path.dirname(path_var.get()))
        if d:
            path_var.set(os.path.join(d, INFO["name"]))

    ctk.CTkButton(path_row, text="Procurar", width=90, height=38, command=browse,
                  fg_color=CARD, hover_color=HAIR, text_color=TXT, border_width=1,
                  border_color=HAIR, font=("Segoe UI", 12, "bold")).pack(
        side="left", padx=(8, 0))

    desk_var = tk.BooleanVar(value=True)
    open_var = tk.BooleanVar(value=True)
    ctk.CTkCheckBox(body, text="Criar atalho na área de trabalho", variable=desk_var,
                    font=("Segoe UI", 12), text_color=TXT, fg_color=ACCENT,
                    hover_color=ACCENT).pack(anchor="w", pady=(16, 0))
    ctk.CTkCheckBox(body, text=f"Abrir o {INFO['name']} ao terminar", variable=open_var,
                    font=("Segoe UI", 12), text_color=TXT, fg_color=ACCENT,
                    hover_color=ACCENT).pack(anchor="w", pady=(10, 0))

    status_lbl = ctk.CTkLabel(body, text="", text_color=DIM, font=("Segoe UI", 11))
    status_lbl.pack(anchor="w", pady=(14, 0))

    footer = ctk.CTkFrame(win, fg_color="transparent")
    footer.pack(fill="x", padx=28, pady=(0, 20), side="bottom")

    def set_status(t):
        status_lbl.configure(text=t)
        win.update()

    def finish_ok(exe):
        set_status("")
        status_lbl.configure(text="✓  Instalado com sucesso!", text_color=ACCENT)
        install_btn.configure(text="Concluir", state="normal",
                              command=lambda: (launch(exe), win.destroy()))

    def launch(exe):
        if open_var.get():
            try:
                os.startfile(exe)
            except OSError:
                pass

    def install():
        install_btn.configure(state="disabled", text="Instalando...")
        try:
            exe = do_install(path_var.get().strip() or default_dir(),
                             desk_var.get(), set_status)
            finish_ok(exe)
        except Exception as e:
            status_lbl.configure(text=f"Erro: {e}", text_color="#E5565B")
            install_btn.configure(state="normal", text="Instalar")

    install_btn = ctk.CTkButton(footer, text="Instalar", height=42, command=install,
                                fg_color=ACCENT, hover_color=ACCENT, text_color="#07130E",
                                font=("Segoe UI", 13, "bold"))
    install_btn.pack(side="right")
    ctk.CTkButton(footer, text="Cancelar", height=42, width=110, command=win.destroy,
                  fg_color=CARD, hover_color=HAIR, text_color=TXT, border_width=1,
                  border_color=HAIR, font=("Segoe UI", 13, "bold")).pack(
        side="right", padx=(0, 10))

    win.mainloop()


# =================================== main ====================================

def is_uninstall():
    if "--uninstall" in sys.argv:
        return True
    return os.path.basename(sys.executable).lower().startswith("uninstall")


if __name__ == "__main__":
    if is_uninstall():
        do_uninstall()
    else:
        run_installer()
