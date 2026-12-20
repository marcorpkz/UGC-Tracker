import sys
import os
import re
import json
import time
import base64
import queue
import threading
import subprocess
import webbrowser
from xml.sax.saxutils import escape as xml_escape
from datetime import datetime, timezone, timedelta

import io
import math
import tkinter as tk
import tkinter.font as tkfont
import customtkinter as ctk
import requests
from PIL import Image, ImageDraw, ImageTk


ctk.set_appearance_mode("dark")

BG = "#0A0B0D"
SURFACE = "#101216"
SURFACE_2 = "#0C0E11"
ELEV = "#16191F"
ELEV_HI = "#1E222A"
BORDER = "#1C2026"
HAIR = "#272C34"
HAIRLINE = "#1B1F26"
TXT = "#ECEDEE"
TXT2 = "#9AA0A6"
DIM = "#646A72"
FAINT = "#3A3F47"
ACCENT = "#2FC896"
ACCENT_HI = "#46D9A9"
ACCENT_DK = "#1C7D5D"
ACCENT_SOFT = "#0E2019"
POS = "#35C88C"
NEG = "#E5565B"
WARN = "#E0A64B"
BLUE = "#6E8BFF"
BLUE_SOFT = "#12172A"
CYAN = "#3FC5E0"
MAGENTA = "#C56BE6"
PURPLE = "#8B7BE8"
TOTAL_COLOR = BLUE
SERIES_COLORS = [POS, MAGENTA, WARN, CYAN, NEG, PURPLE]

FONT = "Segoe UI"
SEMI = "Segoe UI Semibold"
MONO = "Consolas"

APP_NAME = "UGC Tracker 45s"
APP_VERSION = "1.0.5"
APP_ID = "45s.UGCTracker"
GITHUB_REPO = "marcorpkz/UGC-Tracker"
UA = "UGCTracker45s"

ROBUX = "\u2B22"  # hexagono, usado como simbolo de Robux

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
THUMB_DIR = os.path.join(BASE_DIR, "thumbs")
DETAILS_FILE = os.path.join(BASE_DIR, "details_cache.json")
RESOURCE_DIR = getattr(sys, "_MEIPASS", BASE_DIR)
ICON_ICO = os.path.join(RESOURCE_DIR, "assets", "icon.ico")

AUTH_URL = "https://users.roblox.com/v1/users/authenticated"
USER_TX_URL = "https://economy.roblox.com/v2/users/{id}/transactions"
GROUP_TX_URL = "https://economy.roblox.com/v2/groups/{id}/transactions"
USER_SUMMARY_URL = "https://economy.roblox.com/v2/users/{id}/revenue/summary/{tf}"
GROUP_SUMMARY_URL = "https://economy.roblox.com/v2/groups/{id}/revenue/summary/{tf}"
USER_CURRENCY_URL = "https://economy.roblox.com/v1/user/currency"
GROUP_CURRENCY_URL = "https://economy.roblox.com/v1/groups/{id}/currency"
THUMB_URL = "https://thumbnails.roblox.com/v1/assets"
ASSET_DETAILS_URL = "https://economy.roblox.com/v2/assets/{id}/details"

# AssetTypeId -> (tipo, categoria) para os itens de avatar mais comuns
ASSET_TYPES = {
    2: ("T-Shirt", "Clothing"), 11: ("Shirt", "Clothing"), 12: ("Pants", "Clothing"),
    8: ("Hat", "Head Accessories"),
    41: ("Hair", "Hair Accessories"),
    42: ("Face", "Face Accessories"),
    43: ("Neck", "Neck Accessories"),
    44: ("Shoulder", "Shoulder Accessories"),
    45: ("Front", "Front Accessories"),
    46: ("Back", "Back Accessories"),
    47: ("Waist", "Waist Accessories"),
    17: ("Head", "Avatar Body"), 18: ("Face", "Avatar Body"),
    27: ("Torso", "Avatar Body"), 28: ("Right Arm", "Avatar Body"),
    29: ("Left Arm", "Avatar Body"), 30: ("Left Leg", "Avatar Body"),
    31: ("Right Leg", "Avatar Body"), 32: ("Package", "Bundles"),
    19: ("Gear", "Gear"),
    64: ("T-Shirt Accessory", "Clothing"), 65: ("Shirt Accessory", "Clothing"),
    66: ("Pants Accessory", "Clothing"), 67: ("Jacket Accessory", "Clothing"),
    68: ("Sweater Accessory", "Clothing"), 69: ("Shorts Accessory", "Clothing"),
    70: ("Left Shoe", "Clothing"), 71: ("Right Shoe", "Clothing"),
    72: ("Dress Skirt Accessory", "Clothing"),
    61: ("Emote", "Animations"),
}

PERIODS = ("today", "7d", "30d")
PERIOD_DAYS = {"today": 1, "7d": 7, "30d": 30}
FETCH_DAYS = 32          # janela buscada (cobre o grafico e o periodo anterior)
CHART_DAYS = 14
PAGE_CAP = 40
FEED_LIMIT = 60
FEED_VIEW = 14      # itens mostrados no feed da página (export usa tudo)
MIN_INTERVAL = 1
MAX_INTERVAL = 120

WEBHOOK_PATTERN = re.compile(
    r"https://(?:(?:canary|ptb)\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]+/?"
)


def font(size, weight="normal", family=FONT):
    return ctk.CTkFont(family=family, size=size, weight=weight)


# ============================ armazenamento seguro ============================

def dpapi(data, decrypt):
    import ctypes
    from ctypes import wintypes

    class BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD),
                    ("pbData", ctypes.POINTER(ctypes.c_char))]

    buf = ctypes.create_string_buffer(data, len(data))
    src = BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    out = BLOB()
    fn = ctypes.windll.crypt32.CryptUnprotectData if decrypt \
        else ctypes.windll.crypt32.CryptProtectData
    ok = fn(ctypes.byref(src), None, None, None, None, 0, ctypes.byref(out))
    if not ok:
        raise OSError("DPAPI")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(out.pbData)


def secret_store(text):
    try:
        return base64.b64encode(dpapi(text.encode("utf-8"), False)).decode("ascii")
    except Exception:
        return ""


def secret_load(blob):
    try:
        return dpapi(base64.b64decode(blob), True).decode("utf-8")
    except Exception:
        return ""


# ================================ configuracao ===============================

DEFAULT_CONFIG = {
    "language": "pt",
    "owner_type": "user",          # user | group
    "group_id": "",
    "cookie_enc": "",              # DPAPI, nunca em texto puro
    "auto_refresh": True,
    "interval": 5,                 # minutos
    "sound": True,
    "toast": True,
    "webhook_url": "",
    "last_alert_id": 0,
    "window": "",
}


def load_config():
    cfg = dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    if isinstance(data, dict):
        for k, default in DEFAULT_CONFIG.items():
            v = data.get(k)
            if isinstance(default, bool):
                if isinstance(v, bool):
                    cfg[k] = v
            elif isinstance(default, int):
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    cfg[k] = int(v)
            elif isinstance(v, str):
                cfg[k] = v
    if cfg["language"] not in ("pt", "en"):
        cfg["language"] = "pt"
    if cfg["owner_type"] not in ("user", "group"):
        cfg["owner_type"] = "user"
    cfg["interval"] = min(max(cfg["interval"], MIN_INTERVAL), MAX_INTERVAL)
    return cfg


def save_config():
    tmp = CONFIG_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        os.replace(tmp, CONFIG_FILE)
    except OSError:
        pass


config = load_config()


# ================================= textos ====================================

STRINGS = {
    "pt": {
        "subtitle": "Acompanhe as vendas dos seus itens em tempo real",
        "connect": "Conectar conta",
        "connected_as": "Conectado como {name}",
        "not_connected": "Nenhuma conta conectada",
        "refresh": "Atualizar",
        "refreshing": "Atualizando...",
        "settings": "Ajustes",
        "updated_at": "Atualizado {t}",
        "never": "nunca",
        "auto_on": "Atualização automática a cada {m} min",
        "auto_off": "Atualização automática desligada",

        "p_today": "Hoje",
        "p_7d": "7 dias",
        "p_30d": "30 dias",

        "kpi_sales": "Vendas",
        "kpi_revenue": "Receita (Robux)",
        "kpi_pending": "A liberar",
        "kpi_items": "Itens vendidos",
        "vs_prev": "vs. período anterior",
        "net_note": "saldo pendente de liberação",

        "chart_title": "Receita por dia",
        "chart_sub": "Últimos {n} dias",
        "chart_empty": "Sem vendas no período",

        "top_title": "Itens mais vendidos",
        "top_empty": "Nenhuma venda ainda neste período",
        "col_sales": "vendas",
        "loading_item": "carregando…",
        "kpi_balance": "Saldo (Robux)",
        "chart_hint": "passe o mouse sobre os pontos para ver os detalhes",
        "range_all": "Tudo",
        "funds_note": "saldo disponível",
        "top_selling": "Item mais vendido",
        "top_grossing": "Item que mais faturou",
        "item_col": "Item",
        "col_type": "Tipo",
        "col_category": "Categoria",
        "col_created": "Criado",
        "col_sales_h": "Vendas",
        "col_revenue_h": "Receita",
        "total": "Total",
        "other": "Outros",

        "feed_title": "Vendas recentes",
        "feed_empty": "As vendas vão aparecer aqui assim que acontecerem",
        "pending_tag": "a liberar",
        "buyer": "para {name}",
        "export": "Exportar CSV",

        "empty_title": "Conecte sua conta do Roblox",
        "empty_body": "Para ver suas vendas de UGC em tempo real, conecte a conta\n"
                      "em que os itens foram publicados.",

        "dlg_connect": "Conectar conta do Roblox",
        "dlg_connect_help":
            "Cole abaixo o código de sessão da SUA conta (.ROBLOSECURITY).\n"
            "Ele fica guardado só neste computador, criptografado pelo Windows,\n"
            "e é usado apenas para ler as suas próprias vendas no Roblox.",
        "dlg_connect_how": "Como encontrar o código",
        "cookie_ph": "Cole aqui o .ROBLOSECURITY",
        "btn_connect": "Conectar",
        "btn_cancel": "Cancelar",
        "connecting": "Conectando...",
        "err_cookie": "Código inválido ou expirado. Faça login no Roblox e copie de novo.",
        "err_net": "Sem conexão com o Roblox. Verifique a internet.",
        "err_group": "Esta conta não tem permissão para ver as finanças do grupo.",
        "err_group_id": "Informe o ID do grupo nos ajustes.",

        "dlg_settings": "Ajustes",
        "set_language": "Idioma",
        "set_source": "Origem das vendas",
        "src_user": "Minha conta",
        "src_group": "Grupo",
        "set_group_id": "ID do grupo",
        "set_auto": "Atualizar sozinho",
        "set_interval": "Intervalo (minutos)",
        "set_sound": "Som quando vender",
        "set_toast": "Aviso na tela quando vender",
        "set_webhook": "Webhook do Discord",
        "webhook_ph": "https://discord.com/api/webhooks/...",
        "btn_test": "Testar",
        "test_ok": "Webhook funcionando",
        "test_fail": "Falhou: {e}",
        "test_invalid": "Link de webhook inválido",
        "btn_disconnect": "Desconectar conta",
        "btn_save": "Salvar",
        "disconnect_confirm": "Desconectar a conta e apagar o código salvo?",

        "toast_title": "Nova venda!",
        "toast_body": "{item}  ·  +{amount} Robux",
        "wh_title": "Nova venda de UGC",
        "wh_body": "**{item}**\n+{amount} Robux (líquido){buyer}",
        "wh_buyer": "  ·  comprador: {name}",
        "update_badge": "⬆  Atualizar para v{v}",
        "update_title": "Atualizar o UGC Tracker 45s",
        "update_body": "Uma nova versão (v{v}) está disponível.\nBaixar e instalar agora? O app reinicia sozinho.",
        "update_now": "Atualizar agora",
        "update_later": "Depois",
        "update_downloading": "Baixando atualização...",
        "update_restart": "Pronto! Reiniciando...",
        "update_failed": "Não consegui atualizar. Abra a página de download.",
        "footer": "UGC TRACKER 45s v{v}   ·   FEITO POR 45s   ·   @desnorte",
        "now": "agora",
        "min_ago": "há {n} min",
        "h_ago": "há {n} h",
        "yesterday": "ontem",
    },
    "en": {
        "subtitle": "Track your item sales in real time",
        "connect": "Connect account",
        "connected_as": "Connected as {name}",
        "not_connected": "No account connected",
        "refresh": "Refresh",
        "refreshing": "Refreshing...",
        "settings": "Settings",
        "updated_at": "Updated {t}",
        "never": "never",
        "auto_on": "Auto refresh every {m} min",
        "auto_off": "Auto refresh off",

        "p_today": "Today",
        "p_7d": "7 days",
        "p_30d": "30 days",

        "kpi_sales": "Sales",
        "kpi_revenue": "Revenue (Robux)",
        "kpi_pending": "Pending",
        "kpi_items": "Items sold",
        "vs_prev": "vs. previous period",
        "net_note": "pending balance to be released",

        "chart_title": "Revenue per day",
        "chart_sub": "Last {n} days",
        "chart_empty": "No sales in this period",

        "top_title": "Best sellers",
        "top_empty": "No sales yet in this period",
        "col_sales": "sales",
        "loading_item": "loading…",
        "kpi_balance": "Balance (Robux)",
        "chart_hint": "hover over the points to see details",
        "range_all": "All",
        "funds_note": "available balance",
        "top_selling": "Top Selling Item",
        "top_grossing": "Top Grossing Item",
        "item_col": "Item",
        "col_type": "Type",
        "col_category": "Category",
        "col_created": "Created",
        "col_sales_h": "Sales",
        "col_revenue_h": "Revenue",
        "total": "Total",
        "other": "Others",

        "feed_title": "Recent sales",
        "feed_empty": "Sales will show up here as they happen",
        "pending_tag": "pending",
        "buyer": "to {name}",
        "export": "Export CSV",

        "empty_title": "Connect your Roblox account",
        "empty_body": "To see your UGC sales in real time, connect the account\n"
                      "the items were published under.",

        "dlg_connect": "Connect Roblox account",
        "dlg_connect_help":
            "Paste YOUR account session code (.ROBLOSECURITY) below.\n"
            "It is stored only on this computer, encrypted by Windows,\n"
            "and used only to read your own Roblox sales.",
        "dlg_connect_how": "How to find the code",
        "cookie_ph": "Paste your .ROBLOSECURITY here",
        "btn_connect": "Connect",
        "btn_cancel": "Cancel",
        "connecting": "Connecting...",
        "err_cookie": "Invalid or expired code. Sign in to Roblox and copy it again.",
        "err_net": "No connection to Roblox. Check your internet.",
        "err_group": "This account can't view the group's finances.",
        "err_group_id": "Set the group ID in settings.",

        "dlg_settings": "Settings",
        "set_language": "Language",
        "set_source": "Sales source",
        "src_user": "My account",
        "src_group": "Group",
        "set_group_id": "Group ID",
        "set_auto": "Auto refresh",
        "set_interval": "Interval (minutes)",
        "set_sound": "Sound on sale",
        "set_toast": "On-screen alert on sale",
        "set_webhook": "Discord webhook",
        "webhook_ph": "https://discord.com/api/webhooks/...",
        "btn_test": "Test",
        "test_ok": "Webhook works",
        "test_fail": "Failed: {e}",
        "test_invalid": "Invalid webhook link",
        "btn_disconnect": "Disconnect account",
        "btn_save": "Save",
        "disconnect_confirm": "Disconnect the account and delete the saved code?",

        "toast_title": "New sale!",
        "toast_body": "{item}  ·  +{amount} Robux",
        "wh_title": "New UGC sale",
        "wh_body": "**{item}**\n+{amount} Robux (net){buyer}",
        "wh_buyer": "  ·  buyer: {name}",
        "update_badge": "⬆  Update to v{v}",
        "update_title": "Update UGC Tracker 45s",
        "update_body": "A new version (v{v}) is available.\nDownload and install now? The app will restart.",
        "update_now": "Update now",
        "update_later": "Later",
        "update_downloading": "Downloading update...",
        "update_restart": "Done! Restarting...",
        "update_failed": "Couldn't update. Open the download page.",
        "footer": "UGC TRACKER 45s v{v}   ·   MADE BY 45s   ·   @desnorte",
        "now": "now",
        "min_ago": "{n} min ago",
        "h_ago": "{n} h ago",
        "yesterday": "yesterday",
    },
}


def tr(key, **kw):
    s = STRINGS[config["language"]].get(key, key)
    return s.format(**kw) if kw else s


def fmt_int(n):
    sep = "." if config["language"] == "pt" else ","
    return f"{int(n):,}".replace(",", sep)


def rel_time(dt):
    delta = datetime.now(timezone.utc) - dt
    secs = delta.total_seconds()
    if secs < 90:
        return tr("now")
    if secs < 3600:
        return tr("min_ago", n=int(secs // 60))
    if secs < 86400:
        return tr("h_ago", n=int(secs // 3600))
    local = dt.astimezone()
    if (datetime.now().date() - local.date()).days == 1:
        return tr("yesterday")
    return local.strftime("%d/%m" if config["language"] == "pt" else "%b %d")


# ============================= cliente Roblox ================================

def parse_created(text):
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return datetime.now(timezone.utc)


def roblox_session(cookie):
    s = requests.Session()
    s.headers["User-Agent"] = UA
    s.cookies[".ROBLOSECURITY"] = cookie
    return s


def fetch_whoami(cookie):
    s = roblox_session(cookie)
    r = s.get(AUTH_URL, timeout=12)
    if r.status_code in (401, 403):
        raise PermissionError("cookie")
    r.raise_for_status()
    d = r.json()
    return {"id": d["id"], "name": d.get("name", ""),
            "display": d.get("displayName", d.get("name", ""))}


def fetch_transactions(cookie, owner_type, owner_id):
    s = roblox_session(cookie)
    base = (GROUP_TX_URL if owner_type == "group" else USER_TX_URL).format(id=owner_id)
    cutoff = datetime.now(timezone.utc) - timedelta(days=FETCH_DAYS)
    records = []
    cursor = None
    for _ in range(PAGE_CAP):
        params = {"transactionType": "Sale", "limit": 100, "sortOrder": "Desc"}
        if cursor:
            params["cursor"] = cursor
        r = s.get(base, params=params, timeout=15)
        if r.status_code in (401, 403):
            raise PermissionError("group" if owner_type == "group" else "cookie")
        r.raise_for_status()
        payload = r.json()
        rows = payload.get("data", [])
        if not rows:
            break
        stop = False
        for row in rows:
            created = parse_created(row.get("created", ""))
            if created < cutoff:
                stop = True
                continue
            details = row.get("details") or {}
            agent = row.get("agent") or {}
            currency = row.get("currency") or {}
            records.append({
                "id": int(row.get("id", 0)),
                "created": created,
                "pending": bool(row.get("isPending", False)),
                "item": details.get("name") or "—",
                "item_id": details.get("id"),
                "buyer": agent.get("name") or "",
                "amount": int(currency.get("amount", 0) or 0),
            })
        cursor = payload.get("nextPageCursor")
        if stop or not cursor:
            break
    records.sort(key=lambda x: x["id"], reverse=True)
    return records


def fetch_pending(cookie, owner_type, owner_id):
    # "Pending Robux" é um saldo corrente (igual ao da aba Revenue do Roblox),
    # não a soma das transações do período. Vem do endpoint de revenue summary.
    s = roblox_session(cookie)
    base = GROUP_SUMMARY_URL if owner_type == "group" else USER_SUMMARY_URL
    url = base.format(id=owner_id, tf="Year")
    try:
        r = s.get(url, timeout=15)
        if r.status_code in (401, 403, 404):
            return None
        r.raise_for_status()
        data = r.json()
        if isinstance(data, dict) and data.get("pendingRobux") is not None:
            return int(data.get("pendingRobux") or 0)
    except (requests.RequestException, ValueError):
        return None
    return None


def fetch_balance(cookie, owner_type, owner_id):
    # Saldo disponível ("Community Funds" do grupo, ou o saldo da conta).
    s = roblox_session(cookie)
    url = GROUP_CURRENCY_URL.format(id=owner_id) if owner_type == "group" \
        else USER_CURRENCY_URL
    try:
        r = s.get(url, timeout=15)
        if r.status_code in (401, 403, 404):
            return None
        r.raise_for_status()
        d = r.json()
        if isinstance(d, dict) and d.get("robux") is not None:
            return int(d.get("robux") or 0)
    except (requests.RequestException, ValueError):
        return None
    return None


# ============================== thumbnails ===================================

_thumb_raw = {}        # item_id -> PIL.Image (RGBA original)
_thumb_cache = {}      # (item_id, size) -> ctk.CTkImage já recortada


def _disk_path(tid):
    return os.path.join(THUMB_DIR, f"{tid}.png")


def _disk_save(tid, content):
    try:
        os.makedirs(THUMB_DIR, exist_ok=True)
        with open(_disk_path(tid), "wb") as f:
            f.write(content)
    except OSError:
        pass


def _disk_load(tid):
    p = _disk_path(tid)
    if os.path.exists(p):
        try:
            return Image.open(p).convert("RGBA")
        except Exception:
            return None
    return None


def fetch_thumbs(cookie, item_ids):
    ids = [i for i in dict.fromkeys(item_ids) if i and i not in _thumb_raw]
    if not ids:
        return
    got = False
    # primeiro o cache em disco
    missing = []
    for i in ids:
        img = _disk_load(i)
        if img is not None:
            _thumb_raw[i] = img
            got = True
        else:
            missing.append(i)
    # depois a API do Roblox
    if missing:
        s = roblox_session(cookie)
        for start in range(0, len(missing), 100):
            chunk = missing[start:start + 100]
            try:
                r = s.get(THUMB_URL, params={
                    "assetIds": ",".join(str(i) for i in chunk),
                    "size": "150x150", "format": "Png", "isCircular": "false"},
                    timeout=15)
                r.raise_for_status()
                rows = r.json().get("data", [])
            except (requests.RequestException, ValueError):
                continue
            for entry in rows:
                tid = entry.get("targetId")
                src = entry.get("imageUrl")
                if entry.get("state") != "Completed" or not src or not tid:
                    continue
                try:
                    raw = requests.get(src, timeout=15)
                    raw.raise_for_status()
                    _thumb_raw[tid] = Image.open(io.BytesIO(raw.content)).convert("RGBA")
                    _disk_save(tid, raw.content)
                    got = True
                except Exception:
                    continue
    if got:
        events.put(("thumbs_ready",))


def _round_img(img, size, radius):
    img = img.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1),
                                           radius=radius, fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def get_thumb(item_id, size, radius=10):
    if not item_id:
        return None
    key = (item_id, size)
    if key in _thumb_cache:
        return _thumb_cache[key]
    base = _thumb_raw.get(item_id)
    if base is None:
        return None
    img = _round_img(base, size, radius)
    cimg = ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
    _thumb_cache[key] = cimg
    return cimg


# ============================ ícone de Robux =================================

_robux_cache = {}


def _hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def robux_icon(size, color):
    # Ícone de Robux no formato oficial: hexágono (ponta p/ cima) de cantos
    # arredondados com um quadrado vazado no centro. Cor sólida (branco/verde
    # conforme o lugar). Margem transparente à direita como espaço antes do nº.
    key = (size, color)
    if key in _robux_cache:
        return _robux_cache[key]
    gap = max(3, round(size * 0.3))
    ss = 4
    w, h = (size + gap) * ss, size * ss
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = (size * ss) / 2, h / 2
    r = size * ss * 0.47
    rgb = _hex2rgb(color) + (255,)
    verts = [(cx + r * math.cos(math.radians(60 * k + 90)),
              cy + r * math.sin(math.radians(60 * k + 90))) for k in range(6)]
    d.polygon(verts, fill=rgb)
    lw = max(1, int(size * ss * 0.16))
    d.line(verts + [verts[0]], fill=rgb, width=lw, joint="curve")
    s = r * 0.5
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [cx - s, cy - s, cx + s, cy + s], radius=int(s * 0.28), fill=255)
    img.paste((0, 0, 0, 0), (0, 0), mask)
    img = img.resize((size + gap, size), Image.LANCZOS)
    cimg = ctk.CTkImage(light_image=img, dark_image=img, size=(size + gap, size))
    _robux_cache[key] = cimg
    return cimg


# ========================== detalhes do item =================================

def load_details():
    try:
        with open(DETAILS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return {}


_details = load_details()   # id(str) -> {"type","category","created"}


def save_details():
    try:
        tmp = DETAILS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(_details, f, ensure_ascii=False)
        os.replace(tmp, DETAILS_FILE)
    except OSError:
        pass


def fetch_details(cookie, item_ids):
    ids = [str(i) for i in dict.fromkeys(item_ids) if i and str(i) not in _details]
    if not ids:
        return
    s = roblox_session(cookie)
    got = False
    for i in ids[:60]:
        try:
            r = s.get(ASSET_DETAILS_URL.format(id=i), timeout=15)
            if r.status_code == 429:
                break
            if r.status_code in (400, 403, 404):
                _details[i] = {"type": "", "category": "", "created": ""}
                got = True
                continue
            if r.status_code >= 400:
                continue
            d = r.json()
            tlabel, cat = ASSET_TYPES.get(d.get("AssetTypeId"), ("Item", "Other"))
            _details[i] = {"type": tlabel, "category": cat,
                           "created": d.get("Created") or ""}
            got = True
        except (requests.RequestException, ValueError):
            continue
    if got:
        save_details()
        events.put(("details_ready",))


def fmt_created(iso):
    if not iso:
        return ""
    try:
        dt = parse_created(iso)
        return dt.strftime("%d/%m/%Y") if config["language"] == "pt" \
            else dt.strftime("%b %d, %Y")
    except Exception:
        return ""


# ============================= trabalho em thread ============================

events = queue.Queue()
busy = False


def worker_connect(cookie):
    try:
        info = fetch_whoami(cookie)
        events.put(("whoami_ok", info, cookie))
    except PermissionError:
        events.put(("whoami_fail", tr("err_cookie")))
    except requests.RequestException:
        events.put(("whoami_fail", tr("err_net")))
    except Exception:
        events.put(("whoami_fail", tr("err_cookie")))


def worker_fetch(cookie, owner_type, owner_id):
    try:
        records = fetch_transactions(cookie, owner_type, owner_id)
        pending = fetch_pending(cookie, owner_type, owner_id)
        balance = fetch_balance(cookie, owner_type, owner_id)
        events.put(("data_ok", records, pending, balance))
    except PermissionError as e:
        events.put(("data_fail", tr("err_group") if str(e) == "group" else tr("err_cookie")))
    except requests.RequestException:
        events.put(("data_fail", tr("err_net")))
    except Exception:
        events.put(("data_fail", tr("err_net")))


def send_webhook(url, title, description, tag):
    payload = {
        "username": APP_NAME,
        "embeds": [{
            "title": title,
            "description": description,
            "color": 0x2FC896,
            "footer": {"text": f"{APP_NAME}  ·  @desnorte"},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }],
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        events.put((tag, r.status_code < 400, f"HTTP {r.status_code}"))
    except requests.RequestException as e:
        events.put((tag, False, type(e).__name__))


def is_webhook(url):
    return bool(url) and WEBHOOK_PATTERN.fullmatch(url) is not None


def play_sound():
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_ICONASTERISK)
    except (ImportError, RuntimeError):
        pass


def windows_toast(title, message):
    if sys.platform != "win32":
        return
    xml = ("<toast><visual><binding template='ToastGeneric'>"
           f"<text>{xml_escape(title)}</text><text>{xml_escape(message)}</text>"
           "</binding></visual></toast>")
    try:
        from winrt.windows.data.xml.dom import XmlDocument
        from winrt.windows.ui.notifications import (
            ToastNotification, ToastNotificationManager)
        doc = XmlDocument()
        doc.load_xml(xml)
        ToastNotificationManager.create_toast_notifier(APP_ID).show(
            ToastNotification(doc))
    except Exception:
        pass


# ============================ atualização automática =========================

DETACHED = 0x08000008


def version_tuple(text):
    return tuple(int(p) for p in re.findall(r"\d+", text)[:3])


def updater_check():
    try:
        r = requests.get(
            f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest",
            headers={"Accept": "application/vnd.github+json", "User-Agent": UA},
            timeout=10)
        if r.status_code != 200:
            return
        d = r.json()
        tag = str(d.get("tag_name") or "")
        html = str(d.get("html_url") or "")
        if not (version_tuple(tag) and version_tuple(tag) > version_tuple(APP_VERSION)):
            return
        if not html.startswith("https://github.com/"):
            return
        asset = None
        for a in d.get("assets", []):
            n = (a.get("name") or "").lower()
            if n.endswith(".exe") and "setup" not in n and "uninstall" not in n:
                asset = a
                break
        if not asset:
            return
        url = asset.get("browser_download_url", "")
        if not url.startswith("https://github.com/"):
            return
        events.put(("update", tag.lstrip("vV"), url, asset.get("size", 0), html))
    except (requests.RequestException, ValueError, KeyError):
        pass


def updater_download(url, size, progress_cb):
    """Baixa a nova versão e troca o exe atual, reiniciando. Só quando 'frozen'."""
    cur = sys.executable
    folder = os.path.dirname(cur)
    new = os.path.join(folder, "update_new.exe")
    with requests.get(url, stream=True, timeout=120,
                      headers={"User-Agent": UA}) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length") or size or 0)
        done = 0
        with open(new, "wb") as f:
            for chunk in r.iter_content(65536):
                if chunk:
                    f.write(chunk)
                    done += len(chunk)
                    if total:
                        progress_cb(done / total)
    if size and os.path.getsize(new) != size:
        os.remove(new)
        raise IOError("download incompleto")
    bat = os.path.join(folder, "update_apply.bat")
    with open(bat, "w", encoding="ascii", errors="ignore") as f:
        f.write("@echo off\r\n")
        f.write("ping 127.0.0.1 -n 3 >nul\r\n")
        f.write(f'move /y "{new}" "{cur}" >nul\r\n')
        f.write(f'start "" "{cur}"\r\n')
        f.write('del "%~f0"\r\n')
    subprocess.Popen(["cmd", "/c", bat], creationflags=DETACHED)


# ================================= agregacao =================================

def window_bounds(period):
    now = datetime.now().astimezone()
    if period == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    else:
        start = now - timedelta(days=PERIOD_DAYS[period])
    prev_start = start - (now - start)
    return prev_start, start, now


def summarize(records, period):
    prev_start, start, now = window_bounds(period)
    cur = {"sales": 0, "revenue": 0, "pending": 0, "items": set()}
    prev = {"sales": 0, "revenue": 0}
    per_item = {}
    per_item_prev = {}
    for r in records:
        local = r["created"].astimezone()
        if local >= start:
            cur["sales"] += 1
            cur["revenue"] += r["amount"]
            cur["items"].add(r["item"])
            if r["pending"]:
                cur["pending"] += r["amount"]
            it = per_item.setdefault(r["item"], {"sales": 0, "revenue": 0})
            it["sales"] += 1
            it["revenue"] += r["amount"]
        elif prev_start <= local < start:
            prev["sales"] += 1
            prev["revenue"] += r["amount"]
            pit = per_item_prev.setdefault(r["item"], {"sales": 0, "revenue": 0})
            pit["sales"] += 1
            pit["revenue"] += r["amount"]
    cur["items"] = len(cur["items"])
    for name, v in per_item.items():
        old = per_item_prev.get(name, {"sales": 0, "revenue": 0})
        v["d_sales"] = delta_pct(v["sales"], old["sales"])
        v["d_revenue"] = delta_pct(v["revenue"], old["revenue"])
    top = sorted(per_item.items(), key=lambda kv: (kv[1]["revenue"], kv[1]["sales"]),
                 reverse=True)
    return cur, prev, top


def daily_series(records, days):
    today = datetime.now().astimezone().date()
    buckets = {today - timedelta(days=i): 0 for i in range(days)}
    for r in records:
        d = r["created"].astimezone().date()
        if d in buckets:
            buckets[d] += r["amount"]
    ordered = sorted(buckets.items())
    return ordered


def delta_pct(cur, prev):
    if prev <= 0:
        return None
    return (cur - prev) / prev * 100.0


# ============================ posição da janela ==============================

DEFAULT_W, DEFAULT_H = 1620, 1040
MIN_W, MIN_H = 1300, 840


def monitor_rects():
    rects = []
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            CB = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HANDLE, wintypes.HANDLE,
                                    ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)

            def cb(hmon, hdc, lprc, lp):
                r = lprc.contents
                rects.append((r.left, r.top, r.right, r.bottom))
                return 1

            ctypes.windll.user32.EnumDisplayMonitors(0, 0, CB(cb), 0)
            if rects:
                return rects
            sw = ctypes.windll.user32.GetSystemMetrics(0)
            sh = ctypes.windll.user32.GetSystemMetrics(1)
            return [(0, 0, sw, sh)]
        except Exception:
            pass
    return [(0, 0, 1920, 1080)]


def place_window(win):
    rects = monitor_rects()
    saved = config.get("window", "")
    m = re.match(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", saved)
    if m:
        sw, sh, sx, sy = map(int, m.groups())
        cx, cy = sx + sw // 2, sy + sh // 2
        for (l, t, r, b) in rects:
            if l <= cx < r and t <= cy < b:
                win.geometry(f"{max(sw, MIN_W)}x{max(sh, MIN_H)}+{sx}+{sy}")
                return
    # sem posição salva: prefere um monitor acima do principal (top < 0)
    above = [rc for rc in rects if rc[1] < 0]
    if above:
        target = min(above, key=lambda rc: rc[1])
    else:
        target = next((rc for rc in rects if rc[0] == 0 and rc[1] == 0), rects[0])
    l, t, r, b = target
    mw, mh = r - l, b - t
    w, h = min(DEFAULT_W, mw), min(DEFAULT_H, mh)
    x, y = l + (mw - w) // 2, t + (mh - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


# =================================== app =====================================

if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except (AttributeError, OSError):
        pass

app = ctk.CTk(fg_color=BG)
app.title(f"{APP_NAME}  ·  by 45s  ·  @desnorte")
if os.path.exists(ICON_ICO):
    try:
        app.iconbitmap(ICON_ICO)
    except tk.TclError:
        pass
app.minsize(MIN_W, MIN_H)
place_window(app)
app.grid_columnconfigure(0, weight=1)
app.grid_rowconfigure(1, weight=1)

# estado
state = {
    "cookie": "",
    "user": None,
    "records": [],
    "period": "today",
    "last_updated": None,
    "pending_balance": None,
    "balance": None,
}
chart_model = {}
chart_state = {"range": 14, "hover": None}   # range: dias visíveis (None = tudo)
kpi_vals = {}
highlight_refs = {}
toast_stack = []


def surface(parent, radius=16, color=SURFACE, border=BORDER):
    return ctk.CTkFrame(parent, fg_color=color, corner_radius=radius,
                        border_width=1, border_color=border)


def label_cap(parent, text, color=DIM, size=11):
    return ctk.CTkLabel(parent, text=text.upper(), text_color=color,
                        font=font(size, "bold"), anchor="w")


def card_hover(card, hi=HAIR):
    # Realce sutil de borda ao passar o mouse (feedback de interatividade).
    def enter(_e):
        card.configure(border_color=hi)

    def leave(_e):
        card.configure(border_color=BORDER)

    def bind_all(wdg):
        wdg.bind("<Enter>", enter)
        wdg.bind("<Leave>", leave)
        for ch in wdg.winfo_children():
            bind_all(ch)
    bind_all(card)


def apply_cursors(root):
    # Cursor de mão em tudo que é clicável (toque profissional).
    try:
        if isinstance(root, ctk.CTkButton):
            root.configure(cursor="hand2")
        elif isinstance(root, ctk.CTkSegmentedButton):
            for b in root._buttons_dict.values():
                b.configure(cursor="hand2")
    except Exception:
        pass
    for ch in root.winfo_children():
        apply_cursors(ch)


def primary_button(parent, text, command, width=0, height=40):
    return ctk.CTkButton(parent, text=text, command=command, width=width,
                         height=height, corner_radius=10, fg_color=ACCENT,
                         hover_color=ACCENT_HI, text_color="#07130E",
                         font=font(13, "bold"))


def ghost_button(parent, text, command, width=0, height=40):
    return ctk.CTkButton(parent, text=text, command=command, width=width,
                         height=height, corner_radius=10, fg_color=ELEV,
                         hover_color=ELEV_HI, text_color=TXT, border_width=1,
                         border_color=HAIR, font=font(13, "bold"))


# -------------------------------- cabeçalho ----------------------------------

header = ctk.CTkFrame(app, fg_color=SURFACE_2, corner_radius=0, height=76,
                      border_width=0)
header.grid(row=0, column=0, sticky="ew")
header.grid_propagate(False)
header.grid_columnconfigure(1, weight=1)

brand = ctk.CTkFrame(header, fg_color="transparent")
brand.grid(row=0, column=0, padx=(26, 0), pady=16, sticky="w")
ctk.CTkLabel(brand, text="UGC Tracker", text_color=TXT,
             font=font(21, "bold", SEMI)).pack(side="left")
ctk.CTkLabel(brand, text="45s", text_color=ACCENT,
             font=font(21, "bold", SEMI)).pack(side="left", padx=(6, 0))
ctk.CTkLabel(brand, text=tr("subtitle"), text_color=DIM,
             font=font(12)).pack(side="left", padx=(16, 0), pady=(4, 0))

right = ctk.CTkFrame(header, fg_color="transparent")
right.grid(row=0, column=2, padx=(0, 22), pady=16, sticky="e")

account_chip = ctk.CTkButton(
    right, text=tr("not_connected"), command=lambda: open_connect(),
    height=40, corner_radius=10, fg_color=ELEV, hover_color=ELEV_HI,
    text_color=TXT2, border_width=1, border_color=HAIR, font=font(12, "bold"),
    anchor="w")
account_chip.pack(side="left", padx=(0, 10))

refresh_btn = primary_button(right, "⟳  " + tr("refresh"), lambda: do_refresh(),
                             height=40)
refresh_btn.pack(side="left", padx=(0, 10))

settings_btn = ghost_button(right, "⚙", lambda: open_settings(), width=44, height=40)
settings_btn.pack(side="left")

update_btn = ctk.CTkButton(
    right, text="", command=lambda: open_update(), height=40, corner_radius=10,
    fg_color="#1D3B30", hover_color="#244A3C", text_color=ACCENT_HI,
    border_width=1, border_color=ACCENT_DK, font=font(12, "bold"))
# escondido até aparecer uma versão nova


# --------------------------------- conteúdo ----------------------------------

# A página inteira rola (como o painel do Roblox); as seções crescem conforme
# o conteúdo, sem scrolls internos concorrentes.
content = ctk.CTkScrollableFrame(app, fg_color="transparent",
                                 scrollbar_button_color=ELEV_HI,
                                 scrollbar_button_hover_color=HAIR)
content.grid(row=1, column=0, sticky="nsew", padx=(26, 14), pady=(16, 8))
content.grid_columnconfigure(0, weight=1)

# linha de controle (período + status)
control = ctk.CTkFrame(content, fg_color="transparent")
control.grid(row=0, column=0, sticky="ew")
control.grid_columnconfigure(1, weight=1)

period_seg = ctk.CTkSegmentedButton(
    control, values=[tr("p_today"), tr("p_7d"), tr("p_30d")],
    command=lambda v: on_period(v), font=font(12, "bold"),
    fg_color=SURFACE, selected_color=ACCENT, selected_hover_color=ACCENT_HI,
    unselected_color=SURFACE, unselected_hover_color=ELEV,
    text_color=TXT2, corner_radius=9, height=36, border_width=1)
period_seg.set(tr("p_today"))
period_seg.grid(row=0, column=0, sticky="w")

status_label = ctk.CTkLabel(control, text=tr("updated_at", t=tr("never")),
                            text_color=DIM, font=font(12), anchor="e")
status_label.grid(row=0, column=1, sticky="e")

# ---- KPIs ----
KPI_DEFS = [
    ("balance", "kpi_balance", True, "funds_note", True),
    ("pending", "kpi_pending", False, "net_note", True),
    ("revenue", "kpi_revenue", False, None, True),
    ("sales", "kpi_sales", False, None, False),
    ("items", "kpi_items", False, None, False),
]
kpi_row = ctk.CTkFrame(content, fg_color="transparent")
kpi_row.grid(row=1, column=0, sticky="ew", pady=(14, 0))
for i in range(len(KPI_DEFS)):
    kpi_row.grid_columnconfigure(i, weight=1, uniform="kpi")


def make_kpi(col, key, cap, accent=False, note=None, robux=False):
    cardf = surface(kpi_row)
    cardf.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 12, 0))
    cardf.grid_columnconfigure(0, weight=1)
    label_cap(cardf, cap).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 0))
    col_v = ACCENT if accent else TXT
    value = ctk.CTkLabel(cardf, text="—", text_color=col_v,
                         font=font(30, "bold", SEMI), anchor="w", compound="left")
    if robux:
        value.configure(image=robux_icon(25, col_v))
    value.grid(row=1, column=0, sticky="w", padx=18, pady=(2, 0))
    sub = ctk.CTkLabel(cardf, text=note or tr("vs_prev"), text_color=DIM,
                       font=font(11), anchor="w")
    sub.grid(row=2, column=0, sticky="w", padx=18, pady=(2, 16))
    card_hover(cardf)
    kpi_vals[key] = (value, sub)


for _i, (_key, _cap, _acc, _note, _rbx) in enumerate(KPI_DEFS):
    make_kpi(_i, _key, tr(_cap), accent=_acc, note=tr(_note) if _note else None,
             robux=_rbx)

# ---- destaques (Top Selling / Top Grossing) ----
highlight_row = ctk.CTkFrame(content, fg_color="transparent")
highlight_row.grid(row=2, column=0, sticky="ew", pady=(14, 0))
highlight_row.grid_columnconfigure(0, weight=1, uniform="hl")
highlight_row.grid_columnconfigure(1, weight=1, uniform="hl")


def make_highlight(col, key, cap):
    cardf = surface(highlight_row)
    cardf.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 14, 0))
    cardf.grid_columnconfigure(1, weight=1)
    holder = ctk.CTkFrame(cardf, fg_color=ELEV, width=60, height=60, corner_radius=13)
    holder.grid(row=0, column=0, rowspan=3, padx=(16, 14), pady=16)
    holder.grid_propagate(False)
    label_cap(cardf, cap).grid(row=0, column=1, sticky="sw", pady=(16, 0))
    nm = ctk.CTkLabel(cardf, text="—", text_color=TXT, font=font(16, "bold", SEMI),
                      anchor="w")
    nm.grid(row=1, column=1, sticky="w")
    val = ctk.CTkLabel(cardf, text="", text_color=ACCENT, font=font(14, "bold"),
                       anchor="w")
    val.grid(row=2, column=1, sticky="nw", pady=(0, 16))
    card_hover(cardf)
    highlight_refs[key] = {"holder": holder, "name": nm, "val": val}


make_highlight(0, "selling", tr("top_selling"))
make_highlight(1, "grossing", tr("top_grossing"))

# ---- gráfico ----
chart_card = surface(content)
chart_card.grid(row=3, column=0, sticky="nsew", pady=(14, 0))
chart_card.grid_columnconfigure(0, weight=1)
chart_card.grid_rowconfigure(1, weight=1)

chart_head = ctk.CTkFrame(chart_card, fg_color="transparent")
chart_head.grid(row=0, column=0, sticky="ew", padx=22, pady=(18, 0))
chart_head.grid_columnconfigure(0, weight=1)
ctk.CTkLabel(chart_head, text=tr("chart_title"), text_color=TXT,
             font=font(15, "bold", SEMI)).grid(row=0, column=0, sticky="w")
ctk.CTkLabel(chart_head, text=tr("chart_hint"), text_color=DIM,
             font=font(11)).grid(row=1, column=0, sticky="w", pady=(1, 0))

RANGE_LABELS = [("7d", 7), ("14d", 14), ("30d", 30), (tr("range_all"), None)]
_range_lookup = {lbl: d for lbl, d in RANGE_LABELS}
range_seg = ctk.CTkSegmentedButton(
    chart_head, values=[lbl for lbl, _ in RANGE_LABELS],
    command=lambda v: set_chart_range(_range_lookup.get(v, 14)),
    font=font(11, "bold"), fg_color=ELEV, selected_color=ACCENT,
    selected_hover_color=ACCENT_HI, unselected_color=ELEV,
    unselected_hover_color=ELEV_HI, text_color=TXT2, corner_radius=8,
    height=30, border_width=0)
range_seg.set("14d")
range_seg.grid(row=0, column=1, rowspan=2, sticky="e")

chart_canvas = tk.Canvas(chart_card, bg=SURFACE, highlightthickness=0, bd=0,
                         height=330)
chart_canvas.grid(row=1, column=0, sticky="nsew", padx=14, pady=(10, 4))
chart_canvas.bind("<Configure>", lambda e: on_chart_configure(e))
chart_canvas.bind("<Motion>", lambda e: on_chart_motion(e))
chart_canvas.bind("<Leave>", lambda e: on_chart_leave(e))

chart_legend = ctk.CTkFrame(chart_card, fg_color="transparent")
chart_legend.grid(row=2, column=0, sticky="w", padx=22, pady=(0, 14))

# ---- tabela de itens + feed ----
bottom = ctk.CTkFrame(content, fg_color="transparent")
bottom.grid(row=4, column=0, sticky="nsew", pady=(14, 0))
bottom.grid_columnconfigure(0, weight=13, uniform="b")
bottom.grid_columnconfigure(1, weight=8, uniform="b")

table_card = surface(bottom)
table_card.grid(row=0, column=0, sticky="new", padx=(0, 14))
table_card.grid_columnconfigure(0, weight=1)
table_card.grid_rowconfigure(1, weight=1)
ctk.CTkLabel(table_card, text=tr("top_title"), text_color=TXT,
             font=font(15, "bold", SEMI)).grid(row=0, column=0, sticky="w",
                                                padx=22, pady=(18, 8))
top_list = ctk.CTkFrame(table_card, fg_color="transparent")
top_list.grid(row=1, column=0, sticky="nsew", padx=(16, 16), pady=(0, 14))
top_list.grid_columnconfigure(0, weight=1)

feed_card = surface(bottom)
feed_card.grid(row=0, column=1, sticky="new")
feed_card.grid_columnconfigure(0, weight=1)
feed_card.grid_rowconfigure(1, weight=1)
feed_head = ctk.CTkFrame(feed_card, fg_color="transparent")
feed_head.grid(row=0, column=0, sticky="ew", padx=22, pady=(18, 10))
feed_head.grid_columnconfigure(0, weight=1)
ctk.CTkLabel(feed_head, text=tr("feed_title"), text_color=TXT,
             font=font(15, "bold", SEMI)).grid(row=0, column=0, sticky="w")
export_btn = ctk.CTkButton(feed_head, text=tr("export"), command=lambda: export_csv(),
                           height=30, width=0, corner_radius=8, fg_color=ELEV,
                           hover_color=ELEV_HI, text_color=TXT2, border_width=1,
                           border_color=HAIR, font=font(11, "bold"))
export_btn.grid(row=0, column=1, sticky="e")
feed_list = ctk.CTkFrame(feed_card, fg_color="transparent")
feed_list.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 14))
feed_list.grid_columnconfigure(0, weight=1)

# ---- rodapé ----
footer = ctk.CTkLabel(app, text=tr("footer", v=APP_VERSION), text_color=FAINT,
                      font=font(10, "bold"))
footer.grid(row=2, column=0, sticky="e", padx=24, pady=(0, 10))

# ---- empty state (sobre o conteúdo quando desconectado) ----
empty = ctk.CTkFrame(app, fg_color=BG)
empty.place(relx=0.5, rely=0.56, anchor="center")
ctk.CTkLabel(empty, text=tr("empty_title"), text_color=TXT,
             font=font(22, "bold", SEMI)).pack()
ctk.CTkLabel(empty, text=tr("empty_body"), text_color=TXT2,
             font=font(13), justify="center").pack(pady=(10, 20))
primary_button(empty, tr("connect"), lambda: open_connect(), width=220,
               height=46).pack()


# ================================ renderização ===============================

def set_delta(sub_label, cur, prev):
    pct = delta_pct(cur, prev)
    if pct is None:
        sub_label.configure(text=tr("vs_prev"), text_color=DIM)
        return
    arrow = "▲" if pct >= 0 else "▼"
    color = POS if pct >= 0 else NEG
    sub_label.configure(text=f"{arrow} {abs(pct):.0f}%   {tr('vs_prev')}", text_color=color)


def render():
    cur, prev, top = summarize(state["records"], state["period"])
    kpi_vals["sales"][0].configure(text=fmt_int(cur["sales"]))
    set_delta(kpi_vals["sales"][1], cur["sales"], prev["sales"])
    kpi_vals["revenue"][0].configure(text=fmt_int(cur["revenue"]))
    set_delta(kpi_vals["revenue"][1], cur["revenue"], prev["revenue"])
    # "A liberar" = saldo pendente TOTAL do grupo, independente do período.
    pend = state["pending_balance"]
    if pend is None:
        pend = sum(r["amount"] for r in state["records"] if r.get("pending"))
    kpi_vals["pending"][0].configure(text=fmt_int(pend))
    bal = state["balance"]
    kpi_vals["balance"][0].configure(text=fmt_int(bal) if bal is not None else "—")
    kpi_vals["items"][0].configure(text=fmt_int(cur["items"]))
    kpi_vals["items"][1].configure(text=tr("vs_prev"), text_color=DIM)
    update_highlights(top)
    render_top(top)
    render_feed()
    build_chart_data()
    render_legend()
    draw_chart()


def update_highlights(top):
    sell = max(top, key=lambda kv: (kv[1]["sales"], kv[1]["revenue"])) if top else None
    gross = top[0] if top else None  # top já vem ordenado por receita
    ids = _id_by_name()
    specs = [
        ("selling", sell, False,
         lambda v: f"{fmt_int(v['sales'])} {tr('col_sales')}"),
        ("grossing", gross, True, lambda v: fmt_int(v["revenue"])),
    ]
    for key, item, robux, valfn in specs:
        ref = highlight_refs[key]
        for w in ref["holder"].winfo_children():
            w.destroy()
        if not item:
            ref["name"].configure(text="—")
            ref["val"].configure(text="", image=None, compound="left")
            continue
        name, v = item
        img = get_thumb(ids.get(name), 58, 12)
        if img is not None:
            ctk.CTkLabel(ref["holder"], text="", image=img).place(
                relx=0.5, rely=0.5, anchor="center")
        else:
            ctk.CTkLabel(ref["holder"], text=ROBUX, text_color=FAINT,
                         font=font(22)).place(relx=0.5, rely=0.5, anchor="center")
        ref["name"].configure(text=name)
        ref["val"].configure(text=valfn(v), compound="left",
                             image=robux_icon(14, ACCENT) if robux else None)


def thumb_widget(parent, item_id, size, radius=10):
    img = get_thumb(item_id, size, radius)
    if img is not None:
        return ctk.CTkLabel(parent, text="", image=img, width=size, height=size)
    ph = ctk.CTkFrame(parent, fg_color=ELEV, width=size, height=size,
                      corner_radius=radius)
    ph.grid_propagate(False)
    ph.pack_propagate(False)
    ctk.CTkLabel(ph, text=ROBUX, text_color=FAINT,
                 font=font(int(size * 0.42))).place(relx=0.5, rely=0.5,
                                                    anchor="center")
    return ph


def _id_by_name():
    out = {}
    for r in state["records"]:
        if r["item"] not in out and r["item_id"]:
            out[r["item"]] = r["item_id"]
    return out


def _delta_bits(pct):
    if pct is None:
        return "", DIM
    arrow = "▲" if pct >= 0 else "▼"
    return f"{arrow}{abs(pct):.0f}%", (POS if pct >= 0 else NEG)


# larguras fixas das colunas da tabela (compartilhadas pelo cabeçalho e linhas)
TCOL_THUMB, TCOL_TYPE, TCOL_CAT = 64, 110, 162
TCOL_CREATED, TCOL_SALES, TCOL_REV = 120, 120, 132
TABLE_LIMIT = 15


def _cfg_table_cols(frame):
    frame.grid_columnconfigure(0, weight=0, minsize=TCOL_THUMB)
    frame.grid_columnconfigure(1, weight=1, minsize=170)
    frame.grid_columnconfigure(2, weight=0, minsize=TCOL_TYPE)
    frame.grid_columnconfigure(3, weight=0, minsize=TCOL_CAT)
    frame.grid_columnconfigure(4, weight=0, minsize=TCOL_CREATED)
    frame.grid_columnconfigure(5, weight=0, minsize=TCOL_SALES)
    frame.grid_columnconfigure(6, weight=0, minsize=TCOL_REV)


def _metric_cell(parent, col, value_text, pct, value_color, robux=False):
    cell = ctk.CTkFrame(parent, fg_color="transparent")
    cell.grid(row=0, column=col, sticky="e", padx=(4, 12))
    dtxt, dcol = _delta_bits(pct)
    if dtxt:
        ctk.CTkLabel(cell, text=dtxt, text_color=dcol,
                     font=font(10, "bold")).pack(side="left", padx=(0, 6))
    lbl = ctk.CTkLabel(cell, text=value_text, text_color=value_color,
                       font=font(13, "bold"), compound="left")
    if robux:
        lbl.configure(image=robux_icon(15, value_color))
    lbl.pack(side="left")


def _row_hover(rowf, on):
    def enter(_e):
        rowf.configure(fg_color=SURFACE_2)

    def leave(_e):
        rowf.configure(fg_color="transparent")
    rowf.bind("<Enter>", enter)
    rowf.bind("<Leave>", leave)
    for ch in rowf.winfo_children():
        ch.bind("<Enter>", enter)
        ch.bind("<Leave>", leave)


def render_top(top):
    for w in top_list.winfo_children():
        w.destroy()
    if not top:
        ctk.CTkLabel(top_list, text=tr("top_empty"), text_color=DIM,
                     font=font(12)).grid(row=0, column=0, pady=30, padx=12)
        return
    ids = _id_by_name()
    gr = 0

    head = ctk.CTkFrame(top_list, fg_color="transparent")
    head.grid(row=gr, column=0, sticky="ew", padx=4, pady=(0, 6))
    gr += 1
    _cfg_table_cols(head)
    heads = [(1, tr("item_col"), "w"), (2, tr("col_type"), "w"),
             (3, tr("col_category"), "w"), (4, tr("col_created"), "w"),
             (5, tr("col_sales_h"), "e"), (6, tr("col_revenue_h") + "  ▼", "e")]
    for col, txt, anc in heads:
        ctk.CTkLabel(head, text=txt.upper(), text_color=DIM, font=font(10, "bold"),
                     anchor="w" if anc == "w" else "e").grid(
            row=0, column=col, sticky=anc, padx=(0 if anc == "w" else 4,
                                                 12 if anc == "e" else 6))
    ctk.CTkFrame(top_list, height=1, fg_color=HAIR).grid(
        row=gr, column=0, sticky="ew", padx=4, pady=(0, 2))
    gr += 1

    rows = top[:TABLE_LIMIT]
    for i, (name, v) in enumerate(rows):
        rowf = ctk.CTkFrame(top_list, fg_color="transparent", corner_radius=8)
        rowf.grid(row=gr, column=0, sticky="ew", padx=4)
        gr += 1
        _cfg_table_cols(rowf)
        det = _details.get(str(ids.get(name)), {})
        thumb_widget(rowf, ids.get(name), 46, 11).grid(
            row=0, column=0, padx=(8, 0), pady=11)
        ctk.CTkLabel(rowf, text=name, text_color=TXT, font=font(13, "bold"),
                     anchor="w", justify="left", wraplength=210).grid(
            row=0, column=1, sticky="w", padx=(12, 8))
        ctk.CTkLabel(rowf, text=det.get("type") or "—", text_color=TXT2,
                     font=font(12), anchor="w").grid(row=0, column=2, sticky="w")
        ctk.CTkLabel(rowf, text=det.get("category") or "—", text_color=TXT2,
                     font=font(12), anchor="w").grid(row=0, column=3, sticky="w")
        ctk.CTkLabel(rowf, text=fmt_created(det.get("created")) or "—",
                     text_color=TXT2, font=font(12), anchor="w").grid(
            row=0, column=4, sticky="w")
        _metric_cell(rowf, 5, fmt_int(v["sales"]), v.get("d_sales"), TXT)
        _metric_cell(rowf, 6, fmt_int(v["revenue"]), v.get("d_revenue"),
                     ACCENT, robux=True)
        _row_hover(rowf, True)
        if i < len(rows) - 1:
            ctk.CTkFrame(top_list, height=1, fg_color=HAIRLINE).grid(
                row=gr, column=0, sticky="ew", padx=4)
            gr += 1


def render_feed():
    for w in feed_list.winfo_children():
        w.destroy()
    recent = sorted(state["records"], key=lambda x: x["id"],
                    reverse=True)[:FEED_VIEW]
    if not recent:
        ctk.CTkLabel(feed_list, text=tr("feed_empty"), text_color=DIM,
                     font=font(12)).grid(row=0, column=0, pady=30, padx=12)
        return
    gr = 0
    for i, r in enumerate(recent):
        rowf = ctk.CTkFrame(feed_list, fg_color="transparent", corner_radius=8)
        rowf.grid(row=gr, column=0, sticky="ew", padx=4)
        gr += 1
        rowf.grid_columnconfigure(1, weight=1)
        thumb_widget(rowf, r["item_id"], 42, 10).grid(
            row=0, column=0, rowspan=2, padx=(8, 12), pady=9)
        ctk.CTkLabel(rowf, text=r["item"], text_color=TXT, font=font(13, "bold"),
                     anchor="w").grid(row=0, column=1, sticky="w", pady=(9, 0))
        meta = rel_time(r["created"])
        if r["buyer"]:
            meta += "   ·   " + tr("buyer", name=r["buyer"])
        if r["pending"]:
            meta += "   ·   " + tr("pending_tag")
        ctk.CTkLabel(rowf, text=meta, text_color=DIM, font=font(11),
                     anchor="w").grid(row=1, column=1, sticky="w", pady=(0, 9))
        amt_col = WARN if r["pending"] else ACCENT
        ctk.CTkLabel(rowf, text=f"+{fmt_int(r['amount'])}", text_color=amt_col,
                     font=font(14, "bold"), anchor="e", compound="left",
                     image=robux_icon(15, amt_col)).grid(
            row=0, column=2, rowspan=2, sticky="e", padx=16)
        _row_hover(rowf, True)
        if i < len(recent) - 1:
            ctk.CTkFrame(feed_list, height=1, fg_color=HAIRLINE).grid(
                row=gr, column=0, sticky="ew", padx=4)
            gr += 1


# ---------------------------------- gráfico ----------------------------------

def _chart_days():
    rng = chart_state["range"]
    if rng is not None:
        return max(2, min(int(rng), 120))
    recs = state["records"]
    if not recs:
        return CHART_DAYS
    today = datetime.now().astimezone().date()
    earliest = min(r["created"].astimezone().date() for r in recs)
    return max(2, min(120, (today - earliest).days + 1))


def build_chart_data():
    days = _chart_days()
    today = datetime.now().astimezone().date()
    dates = [today - timedelta(days=i) for i in range(days - 1, -1, -1)]
    idx = {d: k for k, d in enumerate(dates)}
    totals = [0] * days
    per_item = {}
    for r in state["records"]:
        d = r["created"].astimezone().date()
        k = idx.get(d)
        if k is None:
            continue
        totals[k] += r["amount"]
        per_item.setdefault(r["item"], [0] * days)
        per_item[r["item"]][k] += r["amount"]
    ranked = sorted(per_item.items(), key=lambda kv: sum(kv[1]), reverse=True)
    series = [(tr("total"), TOTAL_COLOR, totals, True)]
    for i, (name, vals) in enumerate(ranked[:5]):
        series.append((name, SERIES_COLORS[i % len(SERIES_COLORS)], vals, False))
    if len(ranked) > 5:
        other = [0] * days
        for _, vals in ranked[5:]:
            for k in range(days):
                other[k] += vals[k]
        series.append((tr("other"), PURPLE, other, False))
    chart_model["dates"] = dates
    chart_model["series"] = series
    chart_model["peak"] = max(totals) if totals else 0
    chart_state["hover"] = None


def render_legend():
    for w in chart_legend.winfo_children():
        w.destroy()
    for name, color, _vals, _is_total in chart_model.get("series", []):
        chip = ctk.CTkFrame(chart_legend, fg_color="transparent")
        chip.pack(side="left", padx=(0, 14))
        ctk.CTkLabel(chip, text="●", text_color=color,
                     font=font(12)).pack(side="left", padx=(0, 5))
        disp = name if len(name) <= 24 else name[:23] + "…"
        ctk.CTkLabel(chip, text=disp, text_color=TXT2,
                     font=font(11)).pack(side="left")


def _smooth(points, steps=16):
    # Catmull-Rom: curva suave que passa por todos os pontos, sem artefatos
    if len(points) < 3:
        return points
    pts = [points[0]] + points + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for t in range(steps):
            u = t / steps
            u2 = u * u
            u3 = u2 * u
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * u
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * u2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * u3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * u
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * u2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * u3)
            out.append((x, y))
    out.append(points[-1])
    return out


def draw_chart():
    c = chart_canvas
    c.delete("all")
    w = c.winfo_width()
    h = c.winfo_height()
    if w < 40 or h < 40:
        return
    dates = chart_model.get("dates") or []
    series = chart_model.get("series") or []
    peak = chart_model.get("peak", 0)
    pad_l, pad_r, pad_t, pad_b = 54, 18, 18, 34
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    if peak <= 0 or not series:
        chart_model["geo"] = None
        c.create_text(w / 2, h / 2, text=tr("chart_empty"), fill=DIM,
                      font=(FONT, 12))
        return

    n = len(dates)
    top_v = peak * 1.08 or 1  # respiro acima do pico

    def px(i):
        return pad_l + (plot_w * i / (n - 1) if n > 1 else plot_w / 2)

    def py(v):
        y = pad_t + plot_h * (1 - (v / top_v if top_v else 0))
        return min(pad_t + plot_h, max(pad_t, y))

    # grade horizontal + rótulos do eixo Y
    for i in range(5):
        gy = pad_t + plot_h * i / 4
        c.create_line(pad_l, gy, w - pad_r, gy, fill=HAIR)
        val = top_v * (4 - i) / 4
        c.create_text(pad_l - 10, gy, text=fmt_int(val), fill=DIM,
                      font=(FONT, 9), anchor="e")

    # rótulos do eixo X (espaçados para não poluir)
    step_lbl = max(1, n // 10)
    for i, d in enumerate(dates):
        if i % step_lbl == 0 or i == n - 1:
            c.create_text(px(i), h - pad_b + 15, text=d.strftime("%d/%m"),
                          fill=DIM, font=(FONT, 8))

    hover = chart_state.get("hover")
    if hover is not None and not (0 <= hover < n):
        hover = None
    # linha de referência do hover (atrás das séries)
    if hover is not None:
        hx = px(hover)
        c.create_line(hx, pad_t, hx, pad_t + plot_h, fill=ELEV_HI, width=1)

    # linhas e marcadores desenhados com PIL (antialias) p/ um visual suave
    photo = _render_series(w, h, n, series, px, py, pad_t, plot_h)
    chart_model["_photo"] = photo
    c.create_image(0, 0, anchor="nw", image=photo)

    # realce do ponto sob o cursor (por cima da imagem)
    if hover is not None:
        for name, color, vals, is_total in series:
            if vals[hover] <= 0 and not is_total:
                continue
            hx2, hy2 = px(hover), py(vals[hover])
            rr = 7 if is_total else 6
            c.create_oval(hx2 - rr, hy2 - rr, hx2 + rr, hy2 + rr,
                          fill=color, outline=BG, width=2)

    chart_model["geo"] = {"pad_l": pad_l, "plot_w": plot_w, "n": n,
                          "step": (plot_w / (n - 1)) if n > 1 else plot_w}
    if hover is not None:
        _draw_chart_tooltip(c, w, pad_t, px(hover), dates[hover], series, hover)


def _render_series(w, h, n, series, px, py, pad_t, plot_h):
    # Renderiza as séries num supersample e reduz (antialias real, ≠ do Canvas).
    ss = 2
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bottom = (pad_t + plot_h)
    for name, color, vals, is_total in sorted(series, key=lambda s: s[3]):
        rgb = _hex2rgb(color)
        pts = [(px(i), py(v)) for i, v in enumerate(vals)]
        sm = _smooth(pts)
        sm = [(x * ss, min(bottom, max(pad_t, y)) * ss) for x, y in sm]
        if len(sm) >= 2:
            lw = int((3.0 if is_total else 2.0) * ss)
            d.line(sm, fill=rgb + (255,), width=lw, joint="curve")
        rr = (3.5 if is_total else 2.6) * ss
        for (mx, my), val in zip(pts, vals):
            if val <= 0 and not is_total:
                continue
            x0, y0 = mx * ss, my * ss
            d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=rgb + (255,),
                      outline=_hex2rgb(SURFACE) + (255,), width=max(1, ss))
    img = img.resize((w, h), Image.LANCZOS)
    return ImageTk.PhotoImage(img)


def _draw_chart_tooltip(c, w, pad_t, hx, date, series, hover):
    mf = tkfont.Font(family=FONT, size=10)
    mfb = tkfont.Font(family=FONT, size=10, weight="bold")
    rows = []  # (color, name, value_text)
    for name, color, vals, _is_total in series:
        disp = name if len(name) <= 26 else name[:25] + "…"
        rows.append((color, disp, fmt_int(vals[hover])))
    title = date.strftime("%d/%m/%Y")
    name_w = max([mf.measure(r[1]) for r in rows] + [mfb.measure(title)])
    val_w = max(mf.measure(r[2]) for r in rows)
    padx, pady, dot, gap, rh = 12, 10, 8, 18, 17
    box_w = padx + dot + 6 + name_w + gap + val_w + padx
    box_h = pady + 18 + len(rows) * rh + pady - 6
    bx = hx + 16
    if bx + box_w > w - 8:
        bx = hx - 16 - box_w
    bx = max(8, bx)
    by = pad_t + 6
    c.create_rectangle(bx, by, bx + box_w, by + box_h, fill=ELEV,
                       outline=HAIR, width=1)
    c.create_text(bx + padx, by + pady, text=title, fill=TXT, anchor="nw",
                  font=(FONT, 10, "bold"))
    cy = by + pady + 20
    for color, disp, valt in rows:
        c.create_oval(bx + padx, cy + 4, bx + padx + dot, cy + 4 + dot,
                      fill=color, outline="")
        c.create_text(bx + padx + dot + 6, cy, text=disp, fill=TXT2,
                      anchor="nw", font=(FONT, 10))
        c.create_text(bx + box_w - padx, cy, text=valt, fill=TXT, anchor="ne",
                      font=(FONT, 10, "bold"))
        cy += rh


def on_chart_configure(ev):
    # Só redesenha quando o tamanho realmente muda (evita redraws ao mover a
    # janela, o que deixava o arraste travado).
    size = (ev.width, ev.height)
    if size == chart_model.get("_size"):
        return
    chart_model["_size"] = size
    draw_chart()


def on_chart_motion(ev):
    geo = chart_model.get("geo")
    if not geo or geo["step"] <= 0:
        return
    i = round((ev.x - geo["pad_l"]) / geo["step"])
    i = max(0, min(geo["n"] - 1, i))
    if i != chart_state.get("hover"):
        chart_state["hover"] = i
        draw_chart()


def on_chart_leave(_ev):
    if chart_state.get("hover") is not None:
        chart_state["hover"] = None
        draw_chart()


def set_chart_range(days):
    chart_state["range"] = days
    build_chart_data()
    render_legend()
    draw_chart()


# ================================= alertas ===================================

def show_toast(item, amount):
    frame = ctk.CTkFrame(app, fg_color=ELEV_HI, corner_radius=12,
                         border_width=1, border_color=ACCENT_DK)
    ctk.CTkLabel(frame, text="●  " + tr("toast_title"), text_color=ACCENT,
                 font=font(12, "bold")).pack(anchor="w", padx=16, pady=(12, 0))
    ctk.CTkLabel(frame, text=tr("toast_body", item=item, amount=fmt_int(amount)),
                 text_color=TXT, font=font(13), anchor="w").pack(
        anchor="w", padx=16, pady=(2, 12))
    toast_stack.append(frame)
    reflow_toasts()
    app.after(6000, lambda: remove_toast(frame))


def reflow_toasts():
    y = 0.95
    for f in reversed(toast_stack):
        f.place(relx=0.985, rely=y, anchor="se")
        y -= 0.09


def remove_toast(frame):
    if frame in toast_stack:
        toast_stack.remove(frame)
        frame.destroy()
        reflow_toasts()


def fire_alerts(new_records):
    for r in sorted(new_records, key=lambda x: x["id"]):
        if config["toast"]:
            show_toast(r["item"], r["amount"])
        if config["sound"]:
            play_sound()
        windows_toast(tr("toast_title"),
                      tr("toast_body", item=r["item"], amount=fmt_int(r["amount"])))
        if is_webhook(config["webhook_url"]):
            buyer = tr("wh_buyer", name=r["buyer"]) if r["buyer"] else ""
            threading.Thread(
                target=send_webhook,
                args=(config["webhook_url"], tr("wh_title"),
                      tr("wh_body", item=r["item"], amount=fmt_int(r["amount"]),
                         buyer=buyer), "webhook_sale"),
                daemon=True).start()


# ================================= ações =====================================

def set_connected(info):
    state["user"] = info
    account_chip.configure(text="●  " + tr("connected_as", name=info["display"]),
                           text_color=TXT)
    empty.place_forget()


def do_refresh():
    global busy
    if busy or not state["cookie"]:
        return
    owner_type = config["owner_type"]
    owner_id = config["group_id"] if owner_type == "group" else state["user"]["id"]
    if owner_type == "group" and not str(owner_id).strip():
        status_label.configure(text=tr("err_group_id"), text_color=NEG)
        return
    busy = True
    refresh_btn.configure(text=tr("refreshing"), state="disabled")
    status_label.configure(text=tr("refreshing"), text_color=TXT2)
    threading.Thread(target=worker_fetch,
                     args=(state["cookie"], owner_type, owner_id), daemon=True).start()


def on_period(value):
    labels = {tr("p_today"): "today", tr("p_7d"): "7d", tr("p_30d"): "30d"}
    state["period"] = labels.get(value, "today")
    if state["records"] or state["user"]:
        render()


def export_csv():
    from tkinter import filedialog
    if not state["records"]:
        return
    path = filedialog.asksaveasfilename(
        defaultextension=".csv", filetypes=[("CSV", "*.csv")],
        initialfile="vendas_ugc.csv")
    if not path:
        return
    try:
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            f.write("data,item,robux,comprador,pendente\n")
            for r in sorted(state["records"], key=lambda x: x["id"], reverse=True):
                when = r["created"].astimezone().strftime("%Y-%m-%d %H:%M")
                item = '"' + r["item"].replace('"', '""') + '"'
                buyer = '"' + r["buyer"].replace('"', '""') + '"'
                f.write(f'{when},{item},{r["amount"]},{buyer},'
                        f'{"sim" if r["pending"] else "nao"}\n')
    except OSError:
        pass


def update_auto_label():
    if config["auto_refresh"]:
        status_hint.configure(text=tr("auto_on", m=config["interval"]))
    else:
        status_hint.configure(text=tr("auto_off"))


status_hint = ctk.CTkLabel(app, text="", text_color=FAINT, font=font(10))
status_hint.grid(row=2, column=0, sticky="w", padx=24, pady=(0, 10))


# ============================ diálogo: conectar ==============================

def modal(title, width, height):
    win = ctk.CTkToplevel(app, fg_color=BG)
    win.title(title)
    win.geometry(f"{width}x{height}")
    win.resizable(False, False)
    win.transient(app)
    win.grab_set()
    app.update_idletasks()
    x = app.winfo_x() + (app.winfo_width() - width) // 2
    y = app.winfo_y() + (app.winfo_height() - height) // 2
    win.geometry(f"{width}x{height}+{x}+{y}")
    if os.path.exists(ICON_ICO):
        win.after(200, lambda: win.iconbitmap(ICON_ICO))
    return win


def open_connect():
    win = modal(tr("dlg_connect"), 540, 400)
    frame = ctk.CTkFrame(win, fg_color="transparent")
    frame.pack(fill="both", expand=True, padx=28, pady=26)
    ctk.CTkLabel(frame, text=tr("dlg_connect"), text_color=TXT,
                 font=font(18, "bold", SEMI)).pack(anchor="w")
    ctk.CTkLabel(frame, text=tr("dlg_connect_help"), text_color=TXT2,
                 font=font(12), justify="left").pack(anchor="w", pady=(10, 4))
    link = ctk.CTkLabel(frame, text="→ " + tr("dlg_connect_how"),
                        text_color=ACCENT, font=font(12, "bold"), cursor="hand2")
    link.pack(anchor="w", pady=(0, 14))
    link.bind("<Button-1>", lambda e: webbrowser.open(
        "https://github.com/" + GITHUB_REPO + "#como-conectar"))

    box = ctk.CTkEntry(frame, height=44, fg_color=SURFACE, border_width=1,
                       border_color=HAIR, text_color=TXT, font=font(11, family=MONO),
                       placeholder_text=tr("cookie_ph"))
    box.pack(fill="x")

    err = ctk.CTkLabel(frame, text="", text_color=NEG, font=font(11), anchor="w")
    err.pack(anchor="w", pady=(8, 0))

    buttons = ctk.CTkFrame(frame, fg_color="transparent")
    buttons.pack(fill="x", side="bottom")
    btn_connect = primary_button(buttons, tr("btn_connect"),
                                 lambda: submit(), width=130)
    btn_connect.pack(side="right")
    ghost_button(buttons, tr("btn_cancel"), win.destroy, width=110).pack(
        side="right", padx=(0, 10))

    def submit():
        cookie = box.get().strip()
        if not cookie:
            return
        btn_connect.configure(text=tr("connecting"), state="disabled")
        err.configure(text="")
        win._cookie_try = cookie
        win._err = err
        win._btn = btn_connect
        connect_dialogs.append(win)
        threading.Thread(target=worker_connect, args=(cookie,), daemon=True).start()

    return win


connect_dialogs = []


# ============================= diálogo: ajustes ==============================

def open_settings():
    win = modal(tr("dlg_settings"), 520, 640)
    frame = ctk.CTkScrollableFrame(win, fg_color=BG)
    frame.pack(fill="both", expand=True, padx=24, pady=20)
    frame.grid_columnconfigure(0, weight=1)

    ctk.CTkLabel(frame, text=tr("dlg_settings"), text_color=TXT,
                 font=font(18, "bold", SEMI)).grid(row=0, column=0, sticky="w",
                                                   pady=(0, 14))

    def section(row, text):
        label_cap(frame, text, color=DIM).grid(row=row, column=0, sticky="w",
                                                pady=(14, 6))

    r = 1
    section(r, tr("set_language")); r += 1
    lang_seg = ctk.CTkSegmentedButton(
        frame, values=["Português", "English"],
        fg_color=SURFACE, selected_color=ACCENT, selected_hover_color=ACCENT_HI,
        unselected_color=SURFACE, unselected_hover_color=ELEV, text_color=TXT2,
        height=34, font=font(12, "bold"))
    lang_seg.set("Português" if config["language"] == "pt" else "English")
    lang_seg.grid(row=r, column=0, sticky="ew"); r += 1

    section(r, tr("set_source")); r += 1
    src_seg = ctk.CTkSegmentedButton(
        frame, values=[tr("src_user"), tr("src_group")],
        fg_color=SURFACE, selected_color=ACCENT, selected_hover_color=ACCENT_HI,
        unselected_color=SURFACE, unselected_hover_color=ELEV, text_color=TXT2,
        height=34, font=font(12, "bold"))
    src_seg.set(tr("src_group") if config["owner_type"] == "group" else tr("src_user"))
    src_seg.grid(row=r, column=0, sticky="ew"); r += 1

    group_entry = ctk.CTkEntry(frame, placeholder_text=tr("set_group_id"),
                               height=38, fg_color=SURFACE, border_color=HAIR,
                               text_color=TXT, font=font(12))
    if config["group_id"]:
        group_entry.insert(0, config["group_id"])
    group_entry.grid(row=r, column=0, sticky="ew", pady=(8, 0)); r += 1

    section(r, tr("set_interval")); r += 1
    auto_var = tk.BooleanVar(value=config["auto_refresh"])
    interval_var = tk.IntVar(value=config["interval"])
    interval_label = ctk.CTkLabel(frame, text=f"{config['interval']} min",
                                  text_color=ACCENT, font=font(12, "bold"))
    interval_label.grid(row=r, column=0, sticky="e")
    auto_switch = ctk.CTkSwitch(
        frame, text=tr("set_auto"), variable=auto_var, font=font(12),
        text_color=TXT, progress_color=ACCENT, button_color=TXT)
    auto_switch.grid(row=r, column=0, sticky="w"); r += 1
    slider = ctk.CTkSlider(frame, from_=MIN_INTERVAL, to=30,
                           number_of_steps=29, progress_color=ACCENT_DK,
                           button_color=ACCENT, button_hover_color=ACCENT_HI,
                           fg_color=SURFACE,
                           command=lambda v: (interval_var.set(int(v)),
                                              interval_label.configure(text=f"{int(v)} min")))
    slider.set(config["interval"])
    slider.grid(row=r, column=0, sticky="ew", pady=(6, 0)); r += 1

    section(r, "Alertas"); r += 1
    sound_var = tk.BooleanVar(value=config["sound"])
    toast_var = tk.BooleanVar(value=config["toast"])
    ctk.CTkSwitch(frame, text=tr("set_sound"), variable=sound_var, font=font(12),
                  text_color=TXT, progress_color=ACCENT, button_color=TXT).grid(
        row=r, column=0, sticky="w", pady=(2, 0)); r += 1
    ctk.CTkSwitch(frame, text=tr("set_toast"), variable=toast_var, font=font(12),
                  text_color=TXT, progress_color=ACCENT, button_color=TXT).grid(
        row=r, column=0, sticky="w", pady=(8, 0)); r += 1

    section(r, tr("set_webhook")); r += 1
    wh_entry = ctk.CTkEntry(frame, placeholder_text=tr("webhook_ph"), height=38,
                            fg_color=SURFACE, border_color=HAIR, text_color=TXT,
                            font=font(11, family=MONO))
    if config["webhook_url"]:
        wh_entry.insert(0, config["webhook_url"])
    wh_entry.grid(row=r, column=0, sticky="ew"); r += 1
    wh_status = ctk.CTkLabel(frame, text="", font=font(11), anchor="w")
    wh_status.grid(row=r, column=0, sticky="w", pady=(4, 0)); r += 1

    def test_webhook():
        url = wh_entry.get().strip()
        if not is_webhook(url):
            wh_status.configure(text=tr("test_invalid"), text_color=NEG)
            return
        wh_status.configure(text="...", text_color=TXT2)
        threading.Thread(
            target=send_webhook,
            args=(url, tr("wh_title"), tr("toast_body", item="Dark Red Cross Beanie",
                  amount="25"), "webhook_test"), daemon=True).start()
        settings_refs["wh_status"] = wh_status

    ghost_button(frame, tr("btn_test"), test_webhook, height=34).grid(
        row=r, column=0, sticky="w"); r += 1

    actions = ctk.CTkFrame(frame, fg_color="transparent")
    actions.grid(row=r, column=0, sticky="ew", pady=(22, 0))
    actions.grid_columnconfigure(0, weight=1)

    def disconnect():
        from tkinter import messagebox
        if not messagebox.askyesno(APP_NAME, tr("disconnect_confirm"), parent=win):
            return
        state["cookie"] = ""
        state["user"] = None
        state["records"] = []
        state["pending_balance"] = None
        state["balance"] = None
        config["cookie_enc"] = ""
        save_config()
        account_chip.configure(text=tr("not_connected"), text_color=TXT2)
        empty.place(relx=0.5, rely=0.56, anchor="center")
        win.destroy()

    if state["cookie"]:
        ctk.CTkButton(actions, text=tr("btn_disconnect"), command=disconnect,
                      height=38, corner_radius=10, fg_color=SURFACE,
                      hover_color="#2A1416", text_color=NEG, border_width=1,
                      border_color="#3A1E20", font=font(12, "bold")).grid(
            row=0, column=0, sticky="w")

    def save():
        config["language"] = "pt" if lang_seg.get() == "Português" else "en"
        config["owner_type"] = "group" if src_seg.get() == tr("src_group") else "user"
        config["group_id"] = group_entry.get().strip()
        config["auto_refresh"] = bool(auto_var.get())
        config["interval"] = min(max(int(interval_var.get()), MIN_INTERVAL), MAX_INTERVAL)
        config["sound"] = bool(sound_var.get())
        config["toast"] = bool(toast_var.get())
        config["webhook_url"] = wh_entry.get().strip()
        save_config()
        win.destroy()
        rebuild_texts()
        update_auto_label()
        if state["cookie"]:
            do_refresh()

    primary_button(actions, tr("btn_save"), save, width=130).grid(
        row=0, column=1, sticky="e")
    return win


settings_refs = {}

# ============================ diálogo: atualizar =============================

update_data = {}
update_refs = {}


def run_update():
    try:
        updater_download(update_data["url"], update_data["size"],
                         lambda f: events.put(("update_progress", f)))
        events.put(("update_ready",))
    except Exception as e:
        events.put(("update_fail", str(e)))


def open_update():
    if not update_data:
        return
    win = modal(tr("update_title"), 480, 290)
    frame = ctk.CTkFrame(win, fg_color="transparent")
    frame.pack(fill="both", expand=True, padx=28, pady=26)
    ctk.CTkLabel(frame, text=tr("update_title"), text_color=TXT,
                 font=font(18, "bold", SEMI)).pack(anchor="w")
    ctk.CTkLabel(frame, text=tr("update_body", v=update_data["version"]),
                 text_color=TXT2, font=font(13), justify="left").pack(
        anchor="w", pady=(10, 14))
    bar = ctk.CTkProgressBar(frame, progress_color=ACCENT, fg_color=ELEV, height=10)
    bar.set(0)
    status = ctk.CTkLabel(frame, text="", text_color=DIM, font=font(11), anchor="w")

    buttons = ctk.CTkFrame(frame, fg_color="transparent")
    buttons.pack(fill="x", side="bottom")

    def start():
        if not getattr(sys, "frozen", False):
            webbrowser.open(update_data.get("html", ""))
            win.destroy()
            return
        go_btn.configure(state="disabled", text=tr("update_downloading"))
        later_btn.configure(state="disabled")
        bar.pack(fill="x", pady=(6, 6))
        status.pack(anchor="w")
        update_refs["bar"] = bar
        update_refs["status"] = status
        threading.Thread(target=run_update, daemon=True).start()

    go_btn = primary_button(buttons, tr("update_now"), start, width=170)
    go_btn.pack(side="right")
    later_btn = ghost_button(buttons, tr("update_later"), win.destroy, width=110)
    later_btn.pack(side="right", padx=(0, 10))
    return win


def rebuild_texts():
    # re-aplica textos que dependem do idioma nos rótulos fixos
    account = state["user"]
    if account:
        account_chip.configure(text="●  " + tr("connected_as", name=account["display"]))
    else:
        account_chip.configure(text=tr("not_connected"))
    refresh_btn.configure(text="⟳  " + tr("refresh"))
    period_seg.configure(values=[tr("p_today"), tr("p_7d"), tr("p_30d")])
    period_seg.set({"today": tr("p_today"), "7d": tr("p_7d"),
                    "30d": tr("p_30d")}[state["period"]])
    footer.configure(text=tr("footer", v=APP_VERSION))
    if state["user"]:
        render()


# ============================== pump de eventos ==============================

def pump():
    global busy
    while not events.empty():
        ev = events.get()
        kind = ev[0]

        if kind == "whoami_ok":
            info, cookie = ev[1], ev[2]
            state["cookie"] = cookie
            config["cookie_enc"] = secret_store(cookie)
            save_config()
            set_connected(info)
            for win in connect_dialogs:
                try:
                    win.destroy()
                except tk.TclError:
                    pass
            connect_dialogs.clear()
            do_refresh()

        elif kind == "whoami_fail":
            for win in connect_dialogs:
                try:
                    win._err.configure(text=ev[1])
                    win._btn.configure(text=tr("btn_connect"), state="normal")
                except (tk.TclError, AttributeError):
                    pass

        elif kind == "data_ok":
            busy = False
            records = ev[1]
            if len(ev) > 2:
                state["pending_balance"] = ev[2]
            if len(ev) > 3:
                state["balance"] = ev[3]
            prev_ids = {r["id"] for r in state["records"]}
            state["records"] = records
            state["last_updated"] = datetime.now()
            refresh_btn.configure(text="⟳  " + tr("refresh"), state="normal")
            status_label.configure(
                text=tr("updated_at", t=state["last_updated"].strftime("%H:%M")),
                text_color=DIM)

            max_id = max((r["id"] for r in records), default=0)
            last_alert = config.get("last_alert_id", 0)
            if last_alert == 0:
                config["last_alert_id"] = max_id
                save_config()
            else:
                new = [r for r in records
                       if r["id"] > last_alert and r["id"] not in prev_ids]
                if new:
                    fire_alerts(new)
                    config["last_alert_id"] = max(last_alert, max_id)
                    save_config()
            render()
            item_ids = [r["item_id"] for r in records if r["item_id"]]
            if item_ids and state["cookie"]:
                missing_thumbs = [i for i in item_ids if i not in _thumb_raw]
                if missing_thumbs:
                    threading.Thread(target=fetch_thumbs,
                                     args=(state["cookie"], missing_thumbs),
                                     daemon=True).start()
                missing_det = [i for i in item_ids if str(i) not in _details]
                if missing_det:
                    threading.Thread(target=fetch_details,
                                     args=(state["cookie"], missing_det),
                                     daemon=True).start()

        elif kind in ("thumbs_ready", "details_ready"):
            if state["records"]:
                _, _, top = summarize(state["records"], state["period"])
                render_top(top)
                render_feed()

        elif kind == "data_fail":
            busy = False
            refresh_btn.configure(text="⟳  " + tr("refresh"), state="normal")
            status_label.configure(text=ev[1], text_color=NEG)

        elif kind == "webhook_test":
            ws = settings_refs.get("wh_status")
            if ws is not None:
                try:
                    if ev[1]:
                        ws.configure(text=tr("test_ok"), text_color=POS)
                    else:
                        ws.configure(text=tr("test_fail", e=ev[2]), text_color=NEG)
                except tk.TclError:
                    pass

        elif kind == "update":
            update_data.update(version=ev[1], url=ev[2], size=ev[3], html=ev[4])
            update_btn.configure(text=tr("update_badge", v=ev[1]))
            update_btn.pack(side="left", padx=(0, 10), before=account_chip)

        elif kind == "update_progress":
            bar = update_refs.get("bar")
            if bar is not None:
                try:
                    bar.set(ev[1])
                    update_refs["status"].configure(text=f"{int(ev[1] * 100)}%")
                except tk.TclError:
                    pass

        elif kind == "update_ready":
            st = update_refs.get("status")
            if st is not None:
                try:
                    st.configure(text=tr("update_restart"), text_color=ACCENT)
                except tk.TclError:
                    pass
            try:
                config["window"] = app.geometry()
                save_config()
            except Exception:
                pass
            app.after(500, lambda: os._exit(0))

        elif kind == "update_fail":
            webbrowser.open(update_data.get("html", ""))
            st = update_refs.get("status")
            if st is not None:
                try:
                    st.configure(text=tr("update_failed"), text_color=NEG)
                except tk.TclError:
                    pass

    app.after(150, pump)


# ============================== auto refresh =================================

def auto_tick():
    if config["auto_refresh"] and state["cookie"] and not busy:
        if state["last_updated"] is None or \
           (datetime.now() - state["last_updated"]).total_seconds() >= config["interval"] * 60:
            do_refresh()
    app.after(20000, auto_tick)


# ================================= início ====================================

def startup():
    saved = config.get("cookie_enc", "")
    if saved:
        cookie = secret_load(saved)
        if cookie:
            state["cookie"] = cookie
            threading.Thread(target=worker_connect, args=(cookie,), daemon=True).start()
    update_auto_label()
    threading.Thread(target=updater_check, daemon=True).start()


def on_close():
    try:
        config["window"] = app.geometry()
        save_config()
    except Exception:
        pass
    app.destroy()


if __name__ == "__main__":
    app.protocol("WM_DELETE_WINDOW", on_close)
    apply_cursors(app)
    pump()
    app.after(500, startup)
    app.after(20000, auto_tick)
    app.mainloop()
