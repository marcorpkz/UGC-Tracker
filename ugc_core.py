"""UGC Tracker 45s — núcleo (backend sem interface).

Toda a lógica que não depende da UI: configuração, cookie seguro (DPAPI),
cliente da API do Roblox, agregação, auto-update. A interface (pywebview +
web) consome estas funções.
"""
import os
import re
import io
import sys
import csv
import json
import base64
import time
import sqlite3
import threading
import subprocess
from datetime import datetime, timezone, timedelta, date

import requests

APP_VERSION = "2.27.0"
APP_NAME = "UGC Tracker 45s"
GITHUB_REPO = "marcorpkz/UGC-Tracker"
UA = "UGCTracker45s"

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
DETAILS_FILE = os.path.join(BASE_DIR, "details_cache.json")
HISTORY_FILE = os.path.join(BASE_DIR, "history.db")

APP_ID = "45s.UGCTracker45s"
_RES_DIR = sys._MEIPASS if getattr(sys, "frozen", False) else BASE_DIR  # noqa: SLF001
ICON_PNG = os.path.join(_RES_DIR, "assets", "icon.png")
SALE_SOUND = os.path.join(_RES_DIR, "assets", "notify.wav")

AUTH_URL = "https://users.roblox.com/v1/users/authenticated"
USER_TX_URL = "https://economy.roblox.com/v2/users/{id}/transactions"
GROUP_TX_URL = "https://economy.roblox.com/v2/groups/{id}/transactions"
USER_SUMMARY_URL = "https://economy.roblox.com/v2/users/{id}/revenue/summary/{tf}"
GROUP_SUMMARY_URL = "https://economy.roblox.com/v2/groups/{id}/revenue/summary/{tf}"
USER_CURRENCY_URL = "https://economy.roblox.com/v1/user/currency"
GROUP_CURRENCY_URL = "https://economy.roblox.com/v1/groups/{id}/currency"
USER_GROUPS_URL = "https://groups.roblox.com/v1/users/{id}/groups/roles"
GROUP_INFO_URL = "https://groups.roblox.com/v1/groups/{id}"
GROUP_ICON_URL = "https://thumbnails.roblox.com/v1/groups/icons"
USER_AVATAR_URL = "https://thumbnails.roblox.com/v1/users/avatar-headshot"
THUMB_URL = "https://thumbnails.roblox.com/v1/assets"
ASSET_DETAILS_URL = "https://economy.roblox.com/v2/assets/{id}/details"

DETACHED = 0x00000008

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

PERIOD_DAYS = {"today": 1, "7d": 7, "30d": 30}
KEEP_PCT = 70     # parte do criador+vendedor numa venda de UGC própria (Roblox fica com ~30%)
STALE_DAYS = 30   # sem vender há este tempo => item considerado "parado"
FETCH_DAYS = 95   # ~3 meses: cobre dia/semana/mês no gráfico e o delta do período anterior
PAGE_CAP = 40
FEED_VIEW = 30
TABLE_LIMIT = 20
MIN_INTERVAL = 1
MAX_INTERVAL = 120

WEBHOOK_PATTERN = re.compile(
    r"https://(?:(?:canary|ptb)\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]+/?")


# ============================ armazenamento seguro ===========================

def _dpapi(data, decrypt):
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
        return base64.b64encode(_dpapi(text.encode("utf-8"), False)).decode("ascii")
    except Exception:
        return ""


def secret_load(blob):
    try:
        return _dpapi(base64.b64decode(blob), True).decode("utf-8")
    except Exception:
        return ""


# ================================ configuração ===============================

THEMES = ("green", "cyan", "blue", "purple", "pink", "amber")

# Cores atribuídas a cada fonte (seletor, legenda, contribuição). Distintas entre si.
SOURCE_COLORS = ("#2FC896", "#4FA9F0", "#B57BF0", "#F070A8",
                 "#E0A83D", "#2FD0C8", "#E0574F", "#6E8BFF")

BRL_PER_1K = 40          # conversão fixa: 1000 Robux = R$ 40 (opção de ver em reais)

DEFAULT_CONFIG = {
    "language": "pt",
    "theme": "green",
    "sources": [],            # [{"label","owner_type","owner_id","cookie_enc"}]
    "active_source": "all",   # owner_key ("user:<id>"/"group:<id>") ou "all"
    "default_source": "",     # fonte aberta ao iniciar ("" = usa a última usada)
    "currency": "robux",      # "robux" ou "brl" (mostra valores em R$)
    "accent": "",             # cor de destaque custom (#RRGGBB); "" = usa o tema
    "sound_file": "",         # caminho de um .wav próprio p/ nova venda; "" = padrão
    "notify_msg": "",         # modelo da mensagem do toast ({item}/{amount}); "" = padrão
    "auto_refresh": True,
    "interval": 5,
    "sound": True,
    "toast": True,
    "daily_summary": True,    # notificacao com o resumo do dia que terminou
    "last_summary_date": "",  # ultima data (YYYY-MM-DD) ja resumida; controle interno
    "sidebar_collapsed": False,  # estado da sidebar (recolhida ou nao)
    "last_view": "painel",    # ultima pagina aberta (painel/itens/vendas)
    "webhook_url": "",
}

config = dict(DEFAULT_CONFIG)

# Múltiplas fontes: cada fonte é uma origem de vendas (conta ou grupo) com cookie
# próprio. _sources é o runtime (cookie decriptado + conta resolvida); a lista
# persistida fica em config["sources"]. _live guarda saldo/a-liberar por fonte.
# _state espelha a VISÃO ATIVA (uma fonte ou "todas somadas") p/ o painel.
_sources = []
_active = "all"
_live = {}
_state = {"records": [], "new_records": [], "thumbs": {}, "details": {},
          "name2id": {}, "pending": 0, "balance": None,
          "user": None, "connected": False}


def load_config():
    global config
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
            elif isinstance(default, list):
                if isinstance(v, list):
                    cfg[k] = v
            elif isinstance(v, str):
                cfg[k] = v
        # migração do modelo antigo (fonte única) p/ lista de fontes
        if not cfg["sources"] and data.get("cookie_enc"):
            cfg["sources"] = _migrate_legacy(data)
    cfg["sources"] = _clean_sources(cfg["sources"])
    if cfg["language"] not in ("pt", "en"):
        cfg["language"] = "pt"
    if cfg["theme"] not in THEMES:
        cfg["theme"] = "green"
    cfg["interval"] = min(max(cfg["interval"], MIN_INTERVAL), MAX_INTERVAL)
    config = cfg
    return cfg


def _migrate_legacy(data):
    """Config 2.x tinha uma fonte só (owner_type + group_id + cookie_enc).
    Vira a 1ª fonte da lista. Conta pessoal: owner_id é resolvido no init()."""
    enc = data.get("cookie_enc") or ""
    if not enc:
        return []
    if data.get("owner_type") == "group":
        gid = str(data.get("group_id") or "").strip()
        if not gid:
            return []
        return [{"label": f"Grupo {gid}", "owner_type": "group",
                 "owner_id": gid, "cookie_enc": enc}]
    return [{"label": "", "owner_type": "user", "owner_id": "", "cookie_enc": enc}]


def _clean_sources(items):
    """Valida/dedup a lista de fontes vinda do disco."""
    out, seen = [], set()
    for s in items if isinstance(items, list) else []:
        if not isinstance(s, dict):
            continue
        ot = s.get("owner_type")
        oid = str(s.get("owner_id") or "").strip()
        enc = s.get("cookie_enc") or ""
        if ot not in ("user", "group") or not enc:
            continue
        if ot == "group" and not oid:
            continue
        key = owner_key(ot, oid) if oid else f"user:?{len(out)}"
        if key in seen:
            continue
        seen.add(key)
        out.append({"label": str(s.get("label") or ""), "owner_type": ot,
                    "owner_id": oid, "cookie_enc": enc})
    return out


def save_config():
    tmp = CONFIG_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        os.replace(tmp, CONFIG_FILE)
    except OSError:
        pass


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
            # A API devolve id=0 nas vendas; o identificador estável é o idHash.
            key = str(row.get("idHash") or row.get("purchaseToken") or "")
            if not key:
                key = "%s|%s|%s" % (row.get("created", ""),
                                    details.get("id"), currency.get("amount"))
            records.append({
                "key": key,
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
    records.sort(key=lambda x: x["created"], reverse=True)
    return records


def fetch_pending(cookie, owner_type, owner_id):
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


def fetch_group_members(cookie, group_id):
    """Nº de membros de um grupo (para as conquistas de membros)."""
    s = roblox_session(cookie)
    try:
        r = s.get(f"https://groups.roblox.com/v1/groups/{group_id}", timeout=15)
        if r.status_code != 200:
            return None
        return int((r.json() or {}).get("memberCount") or 0)
    except (requests.RequestException, ValueError, TypeError):
        return None


def fetch_balance(cookie, owner_type, owner_id):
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


def fetch_user_groups(cookie, user_id):
    """Grupos da conta (dono primeiro, depois rank alto) p/ escolher qual
    rastrear ao adicionar uma fonte. Quem não tiver permissão de receita só
    descobre no refresh (erro 'group'), o que a UI já trata."""
    s = roblox_session(cookie)
    try:
        r = s.get(USER_GROUPS_URL.format(id=user_id), timeout=15)
        r.raise_for_status()
        rows = r.json().get("data", [])
    except (requests.RequestException, ValueError):
        return []
    out = []
    for row in rows:
        grp = row.get("group") or {}
        role = row.get("role") or {}
        gid = grp.get("id")
        if not gid:
            continue
        is_owner = (grp.get("owner") or {}).get("userId") == user_id
        out.append({"id": str(gid), "name": grp.get("name") or f"Grupo {gid}",
                    "rank": int(role.get("rank", 0) or 0), "isOwner": bool(is_owner)})
    out.sort(key=lambda g: (not g["isOwner"], -g["rank"]))
    return out


_group_names = {}     # group_id -> nome (cache)
_source_icons = {}    # owner_key -> imageUrl do icone/avatar (cache)


def fetch_group_name(gid, cookie=""):
    """Nome real do grupo (endpoint publico). Cacheado p/ não repetir."""
    gid = str(gid or "").strip()
    if not gid:
        return ""
    if gid in _group_names:
        return _group_names[gid]
    try:
        r = roblox_session(cookie).get(GROUP_INFO_URL.format(id=gid), timeout=15)
        r.raise_for_status()
        name = (r.json() or {}).get("name") or ""
    except (requests.RequestException, ValueError):
        name = ""
    if name:
        _group_names[gid] = name
    return name


def fetch_source_icons(items, cookie=""):
    """items = [(owner_key, owner_type, owner_id)]. Busca o icone do grupo /
    avatar da conta (thumbnails). Cacheado por owner_key. Devolve {key: url}."""
    todo = [(k, ot, str(oid)) for (k, ot, oid) in items if oid and k not in _source_icons]
    groups = [oid for (k, ot, oid) in todo if ot == "group"]
    users = [oid for (k, ot, oid) in todo if ot == "user"]

    def grab(url, ids, otype, param):
        s = roblox_session(cookie)
        for start in range(0, len(ids), 100):
            chunk = ids[start:start + 100]
            try:
                r = s.get(url, params={param: ",".join(chunk), "size": "150x150",
                                       "format": "Png", "isCircular": "false"}, timeout=15)
                r.raise_for_status()
                rows = r.json().get("data", [])
            except (requests.RequestException, ValueError):
                continue
            for e in rows:
                tid, src = e.get("targetId"), e.get("imageUrl")
                if e.get("state") == "Completed" and src and tid:
                    _source_icons[owner_key(otype, str(tid))] = src

    if groups:
        grab(GROUP_ICON_URL, groups, "group", "groupIds")
    if users:
        grab(USER_AVATAR_URL, users, "user", "userIds")
    return {k: _source_icons.get(k) for (k, ot, oid) in items}


_thumb_urls = {}      # asset_id -> imageUrl (cache em memória)


def fetch_thumb_urls(cookie, item_ids):
    ids = [i for i in dict.fromkeys(item_ids) if i and i not in _thumb_urls]
    if ids:
        s = roblox_session(cookie)
        for start in range(0, len(ids), 100):
            chunk = ids[start:start + 100]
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
                if entry.get("state") == "Completed" and src and tid:
                    _thumb_urls[tid] = src
    return {i: _thumb_urls.get(i) for i in item_ids if i}


def load_details():
    try:
        with open(DETAILS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return {}


_details = load_details()


def save_details():
    try:
        tmp = DETAILS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(_details, f, ensure_ascii=False)
        os.replace(tmp, DETAILS_FILE)
    except OSError:
        pass


def fetch_details_map(cookie, item_ids):
    ids = [str(i) for i in dict.fromkeys(item_ids) if i and str(i) not in _details]
    if ids:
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
    return {str(i): _details.get(str(i), {}) for i in item_ids if i}


# ========================= histórico (SQLite local) ==========================
# A API do Roblox só devolve ~3 meses. Guardamos cada venda num banco local
# (sqlite3 da stdlib, sem dependência nova) para acumular histórico de longo
# prazo. owner_key = "user:<id>" ou "group:<id>" — já separa por origem,
# preparando o terreno para várias contas/grupos.

def owner_key(owner_type, owner_id):
    return f"{owner_type}:{owner_id}"


def _db():
    conn = sqlite3.connect(HISTORY_FILE, timeout=5)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS sales (
            owner_key TEXT NOT NULL,
            tx_key    TEXT NOT NULL,
            created   TEXT NOT NULL,
            pending   INTEGER NOT NULL,
            item      TEXT,
            item_id   INTEGER,
            buyer     TEXT,
            amount    INTEGER NOT NULL,
            PRIMARY KEY (owner_key, tx_key)
        )""")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_sales_owner_created "
        "ON sales(owner_key, created)")
    return conn


def history_save(okey, records):
    """Insere/atualiza as vendas buscadas. Uma venda pode mudar de 'a liberar'
    para liberada (ou ter o nome corrigido), por isso ON CONFLICT atualiza."""
    if not okey or not records:
        return
    rows = [(
        okey, r["key"],
        r["created"].astimezone(timezone.utc).isoformat(),
        1 if r["pending"] else 0,
        r["item"], r["item_id"], r["buyer"], r["amount"],
    ) for r in records]
    try:
        conn = _db()
        with conn:
            conn.executemany(
                """INSERT INTO sales
                     (owner_key, tx_key, created, pending, item, item_id, buyer, amount)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(owner_key, tx_key) DO UPDATE SET
                     created=excluded.created, pending=excluded.pending,
                     item=excluded.item, item_id=excluded.item_id,
                     buyer=excluded.buyer, amount=excluded.amount""", rows)
        conn.close()
    except sqlite3.Error:
        pass


def history_keys(okey):
    """Conjunto das chaves (tx_key) já guardadas — para detetar vendas novas."""
    if not okey:
        return set()
    try:
        conn = _db()
        cur = conn.execute(
            "SELECT tx_key FROM sales WHERE owner_key=?", (okey,))
        out = {row[0] for row in cur.fetchall()}
        conn.close()
        return out
    except sqlite3.Error:
        return set()


def history_load(okey):
    """Carrega todo o histórico de uma origem (mais recente primeiro)."""
    if not okey:
        return []
    try:
        conn = _db()
        cur = conn.execute(
            """SELECT tx_key, created, pending, item, item_id, buyer, amount
                 FROM sales WHERE owner_key=? ORDER BY created DESC""", (okey,))
        out = [{
            "key": row[0],
            "created": parse_created(row[1]),
            "pending": bool(row[2]),
            "item": row[3] or "—",
            "item_id": row[4],
            "buyer": row[5] or "",
            "amount": row[6],
        } for row in cur.fetchall()]
        conn.close()
        return out
    except sqlite3.Error:
        return []


def history_count(okey):
    if not okey:
        return 0
    try:
        conn = _db()
        n = conn.execute(
            "SELECT COUNT(*) FROM sales WHERE owner_key=?", (okey,)).fetchone()[0]
        conn.close()
        return int(n)
    except sqlite3.Error:
        return 0


# ================================= agregação =================================

def _parse_day(text, end_of_day):
    """Converte 'YYYY-MM-DD' num datetime local (início ou fim do dia)."""
    try:
        d = datetime.strptime(str(text), "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None
    tz = datetime.now().astimezone().tzinfo
    if end_of_day:
        return datetime(d.year, d.month, d.day, 23, 59, 59, 999999, tzinfo=tz)
    return datetime(d.year, d.month, d.day, 0, 0, 0, 0, tzinfo=tz)


def window_bounds(period, start=None, end=None):
    """Retorna (início do período anterior, início, fim). Com start/end
    ('YYYY-MM-DD') usa o intervalo escolhido; senão, o preset (today/7d/30d)."""
    now = datetime.now().astimezone()
    if start and end:
        s = _parse_day(start, False)
        e = _parse_day(end, True)
        if s and e:
            if e < s:
                s, e = e, s
            return s - (e - s), s, e
    if period == "all":
        s = datetime(2000, 1, 1, tzinfo=now.tzinfo)   # antes de qualquer venda
        return s - (now - s), s, now
    if period == "today":
        s = now.replace(hour=0, minute=0, second=0, microsecond=0)
    else:
        s = now - timedelta(days=PERIOD_DAYS.get(period, 30))
    return s - (now - s), s, now


def delta_pct(cur, prev):
    if prev <= 0:
        return None
    return (cur - prev) / prev * 100.0


def summarize(records, period, start=None, end=None):
    prev_start, win_start, win_end = window_bounds(period, start, end)
    # só há "período anterior" válido se tivermos histórico cobrindo-o inteiro;
    # senão o delta compara com dados incompletos e estoura (ex.: 17570%).
    earliest = min((r["created"].astimezone() for r in records), default=None)
    prev_ok = earliest is not None and prev_start >= earliest
    cur = {"sales": 0, "revenue": 0, "pending": 0, "items": set()}
    prev = {"sales": 0, "revenue": 0}
    per_item, per_item_prev = {}, {}
    for r in records:
        local = r["created"].astimezone()
        if win_start <= local <= win_end:
            cur["sales"] += 1
            cur["revenue"] += r["amount"]
            cur["items"].add(r["item"])
            if r["pending"]:
                cur["pending"] += r["amount"]
            it = per_item.setdefault(r["item"], {"sales": 0, "revenue": 0})
            it["sales"] += 1
            it["revenue"] += r["amount"]
        elif prev_start <= local < win_start:
            prev["sales"] += 1
            prev["revenue"] += r["amount"]
            pit = per_item_prev.setdefault(r["item"], {"sales": 0, "revenue": 0})
            pit["sales"] += 1
            pit["revenue"] += r["amount"]
    cur["items"] = len(cur["items"])
    for name, v in per_item.items():
        old = per_item_prev.get(name, {"sales": 0, "revenue": 0})
        v["d_sales"] = delta_pct(v["sales"], old["sales"]) if prev_ok else None
        v["d_revenue"] = delta_pct(v["revenue"], old["revenue"]) if prev_ok else None
    prev["valid"] = prev_ok
    top = sorted(per_item.items(),
                 key=lambda kv: (kv[1]["revenue"], kv[1]["sales"]), reverse=True)
    return cur, prev, top


def _chart_data(records, days=None):
    today = datetime.now().astimezone().date()
    if days is None:
        if records:
            earliest = min(r["created"].astimezone().date() for r in records)
            days = (today - earliest).days + 1
        else:
            days = 30
        days = max(30, min(days, 1500))   # cobre todo o histórico (cap ~4 anos)
    dates = [today - timedelta(days=i) for i in range(days - 1, -1, -1)]
    idx = {d: k for k, d in enumerate(dates)}
    totals_r = [0] * days          # receita (Robux) por dia
    totals_c = [0] * days          # nº de vendas por dia
    per_item = {}                  # nome -> {"rev": [...], "cnt": [...]}
    for r in records:
        k = idx.get(r["created"].astimezone().date())
        if k is None:
            continue
        totals_r[k] += r["amount"]
        totals_c[k] += 1
        it = per_item.setdefault(r["item"], {"rev": [0] * days, "cnt": [0] * days})
        it["rev"][k] += r["amount"]
        it["cnt"][k] += 1
    ranked = sorted(per_item.items(), key=lambda kv: sum(kv[1]["rev"]), reverse=True)
    series = [{"name": "Total", "values": totals_r, "counts": totals_c, "isTotal": True}]
    for name, d in ranked[:5]:
        series.append({"name": name, "values": d["rev"], "counts": d["cnt"], "isTotal": False})
    if len(ranked) > 5:
        other_r = [0] * days
        other_c = [0] * days
        for _, d in ranked[5:]:
            for k in range(days):
                other_r[k] += d["rev"][k]
                other_c[k] += d["cnt"][k]
        series.append({"name": "Outros", "values": other_r, "counts": other_c, "isTotal": False})
    return {"dates": [d.isoformat() for d in dates], "series": series}


def _chart_single(rows):
    """Série diária de receita de um único item (do 1º registro até hoje)."""
    today = datetime.now().astimezone().date()
    earliest = min(r["created"].astimezone().date() for r in rows)
    days = max(7, min((today - earliest).days + 1, 1500))
    dates = [today - timedelta(days=i) for i in range(days - 1, -1, -1)]
    idx = {d: k for k, d in enumerate(dates)}
    vals = [0] * days
    cnts = [0] * days
    for r in rows:
        k = idx.get(r["created"].astimezone().date())
        if k is not None:
            vals[k] += r["amount"]
            cnts[k] += 1
    return {"dates": [d.isoformat() for d in dates], "values": vals, "counts": cnts}


def revenue_breakdown(net, keep_pct=KEEP_PCT):
    """O 'amount' de cada venda é o LÍQUIDO (o que o Roblox credita). Estima o
    bruto (preço cheio pago pelo comprador) e a taxa do Roblox, assumindo que
    você fica com keep_pct% da venda."""
    keep = keep_pct / 100.0
    gross = round(net / keep) if keep > 0 else net
    return {"net": net, "gross": gross, "fee": max(0, gross - net), "keepPct": keep_pct}


def insights(records, period, start=None, end=None):
    """Melhor dia (dentro do período) e itens parados (globais: já venderam mas
    sem nenhuma venda há >= STALE_DAYS dias)."""
    _, win_start, win_end = window_bounds(period, start, end)
    by_day = {}
    for r in records:
        local = r["created"].astimezone()
        if win_start <= local <= win_end:
            e = by_day.setdefault(local.date(), {"revenue": 0, "sales": 0})
            e["revenue"] += r["amount"]
            e["sales"] += 1
    best = None
    if by_day:
        bd, bv = max(by_day.items(),
                     key=lambda kv: (kv[1]["revenue"], kv[1]["sales"]))
        best = {"date": bd.isoformat(), "revenue": bv["revenue"], "sales": bv["sales"]}
    now = datetime.now().astimezone()
    per_item = {}
    for r in records:
        it = per_item.setdefault(
            r["item"], {"last": None, "sales": 0, "revenue": 0, "id": None})
        it["sales"] += 1
        it["revenue"] += r["amount"]
        if r["item_id"] and not it["id"]:
            it["id"] = r["item_id"]
        local = r["created"].astimezone()
        if it["last"] is None or local > it["last"]:
            it["last"] = local
    stale = []
    for name, v in per_item.items():
        days = (now - v["last"]).days if v["last"] else 0
        if days >= STALE_DAYS:
            stale.append({"name": name, "assetId": v["id"],
                          "lastSale": v["last"].isoformat(), "days": days,
                          "sales": v["sales"], "revenue": v["revenue"]})
    stale.sort(key=lambda x: x["lastSale"], reverse=True)
    return {"bestDay": best, "stale": {"count": len(stale), "items": stale[:12]}}


# ============================= montagem da UI ================================

def _source_key(s):
    oid = str(s.get("owner_id") or "").strip()
    return owner_key(s["owner_type"], oid) if oid else ""


def _default_label(owner_type, owner_id, user):
    if owner_type == "group":
        return f"Grupo {owner_id}"
    u = user or {}
    return u.get("display") or u.get("name") or f"Conta {owner_id}"


def _load_sources():
    """Constrói o runtime _sources a partir de config['sources']."""
    global _sources
    out = []
    for s in config.get("sources", []):
        out.append({
            "label": s.get("label") or "",
            "owner_type": s["owner_type"],
            "owner_id": str(s.get("owner_id") or "").strip(),
            "cookie_enc": s.get("cookie_enc") or "",
            "cookie": secret_load(s.get("cookie_enc") or ""),
            "color": s.get("color") or "",
            "name": "", "icon": None,
            "user": None, "connected": False, "error": None,
        })
    _sources = out


def _persist_sources():
    config["sources"] = [{
        "label": s["label"], "owner_type": s["owner_type"],
        "owner_id": s["owner_id"], "cookie_enc": s["cookie_enc"],
        "color": s.get("color") or "",
    } for s in _sources]
    save_config()


def _assign_colors():
    """Garante uma cor distinta p/ cada fonte (as já definidas são mantidas)."""
    used = {s.get("color") for s in _sources if s.get("color")}
    for s in _sources:
        if not s.get("color"):
            c = next((x for x in SOURCE_COLORS if x not in used), None) \
                or SOURCE_COLORS[len(used) % len(SOURCE_COLORS)]
            s["color"] = c
            used.add(c)


def _enrich_sources():
    """Resolve o nome (real, do grupo), o ícone e a cor de cada fonte."""
    for s in _sources:
        if s["owner_type"] == "group":
            s["name"] = (fetch_group_name(s["owner_id"], s.get("cookie") or "")
                         or s.get("name") or f"Grupo {s['owner_id']}")
        else:
            u = s.get("user") or {}
            s["name"] = (u.get("display") or u.get("name") or s.get("name")
                         or f"Conta {s['owner_id']}")
    icons = fetch_source_icons(
        [(_source_key(s), s["owner_type"], s["owner_id"])
         for s in _sources if _source_key(s)])
    for s in _sources:
        s["icon"] = icons.get(_source_key(s))
    _assign_colors()


def _active_keys():
    """Chaves de fonte da visão ativa (a fonte escolhida ou todas)."""
    keys = [k for k in (_source_key(s) for s in _sources) if k]
    if _active == "all":
        return keys
    return [_active] if _active in keys else keys


def _any_connected():
    return any(s.get("connected") and _source_key(s) for s in _sources)


def list_sources():
    """Fontes p/ a UI (sem cookie). 'key' = owner_key, identidade estável."""
    return [{
        "key": _source_key(s), "label": s.get("label") or s.get("name") or _source_key(s),
        "owner_type": s["owner_type"], "owner_id": s["owner_id"],
        "name": s.get("name") or "", "icon": s.get("icon"),
        "color": s.get("color") or "",
        "connected": bool(s.get("connected")), "error": s.get("error"),
        "user": s.get("user"),
    } for s in _sources if _source_key(s)]


def _item_payload(name, v, name2id, thumbs, details):
    aid = name2id.get(name)
    det = details.get(str(aid), {}) if aid else {}
    return {
        "name": name, "assetId": aid,
        "type": det.get("type") or "", "category": det.get("category") or "",
        "created": det.get("created") or "",
        "sales": v["sales"], "revenue": v["revenue"],
        "dSales": v.get("d_sales"), "dRevenue": v.get("d_revenue"),
        "thumb": thumbs.get(aid) if aid else None,
    }


def refresh_all():
    """Busca na API cada fonte da visão ativa, grava no histórico (SQLite) e
    atualiza o saldo/a-liberar por fonte (_live) e os registros novos. Reconstrói
    a visão ativa em _state. Retorna erro só se NENHUMA fonte pôde atualizar."""
    targets = [s for s in _sources if _source_key(s) in _active_keys()]
    if not targets:
        return "not_connected"
    new_records, all_ids = [], []
    ok_any, last_err = False, None
    for s in targets:
        key = _source_key(s)
        if not s.get("connected") or not s["cookie"]:
            last_err = s.get("error") or "cookie"
            continue
        try:
            fresh = fetch_transactions(s["cookie"], s["owner_type"], s["owner_id"])
        except PermissionError as e:
            s["error"] = "group" if str(e) == "group" else "cookie"
            last_err = s["error"]
            continue
        except requests.RequestException:
            last_err = "network"
            continue
        existing = history_keys(key)
        had = bool(existing)
        history_save(key, fresh)
        if had:
            new_records += [r for r in fresh if r["key"] not in existing]
        recs = history_load(key)
        pending = fetch_pending(s["cookie"], s["owner_type"], s["owner_id"])
        if pending is None:
            pending = sum(r["amount"] for r in recs if r["pending"])
        _live[key] = {"pending": pending or 0,
                      "balance": fetch_balance(s["cookie"], s["owner_type"], s["owner_id"])}
        all_ids += [r["item_id"] for r in recs if r["item_id"]]
        s["error"] = None
        ok_any = True
    if not ok_any:
        return last_err or "network"
    # miniaturas/detalhes são compartilhados; usa o cookie de qualquer fonte ok
    ck = next((s["cookie"] for s in targets
               if s.get("connected") and s["cookie"]), "")
    ids = [i for i in dict.fromkeys(all_ids) if i]
    if ck:
        fetch_details_map(ck, ids)
        fetch_thumb_urls(ck, ids)
    _state["new_records"] = new_records
    _update_group_members()
    _rebuild_state()
    return None


def _update_group_members():
    """Guarda o maior nº de membros entre os grupos (só cresce, p/ a conquista)."""
    best = 0
    for s in _sources:
        if (s.get("owner_type") == "group" and s.get("connected")
                and s.get("cookie")):
            m = fetch_group_members(s["cookie"], s["owner_id"])
            if m and m > best:
                best = m
    if best and best > (config.get("group_members") or 0):
        config["group_members"] = best
        save_config()


def _rebuild_state():
    """Monta _state (records/thumbs/kpis de carteira) da visão ativa a partir do
    histórico local — instantâneo ao trocar de fonte ou período (sem rede)."""
    keys = _active_keys()
    records = []
    for k in keys:
        recs = history_load(k)
        for r in recs:
            r["_src"] = k          # marca a fonte p/ a divisão da visão "Todas"
        records += recs
    records.sort(key=lambda x: x["created"], reverse=True)
    name2id = {}
    for r in records:
        if r["item"] not in name2id and r["item_id"]:
            name2id[r["item"]] = r["item_id"]
    ids = [i for i in dict.fromkeys(r["item_id"] for r in records) if i]
    ck = next((s["cookie"] for s in _sources
               if s.get("connected") and s["cookie"]), "")
    _state["records"] = records
    _state["name2id"] = name2id
    _state["details"] = fetch_details_map(ck, ids)
    _state["thumbs"] = {i: _thumb_urls.get(i) for i in ids if i}
    _state["pending"] = sum((_live.get(k, {}).get("pending") or 0) for k in keys)
    bals = [_live.get(k, {}).get("balance") for k in keys]
    bals = [b for b in bals if b is not None]
    _state["balance"] = sum(bals) if bals else None
    _state["connected"] = bool(keys)
    if _active == "all":
        _state["user"] = {"all": True, "count": len(keys)}
    else:
        s = next((x for x in _sources if _source_key(x) == _active), None)
        _state["user"] = (s and s.get("user")) or (
            {"display": s.get("label")} if s else None)


# ============================= notificação nativa ============================

POWERSHELL_APP_ID = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"
_toast_app_id = POWERSHELL_APP_ID


def register_notification_app():
    """Registra um AppUserModelId (HKCU) para os toasts saírem com o nome e o
    ícone do app, em vez de 'Windows PowerShell'. Chamada uma vez no init()."""
    global _toast_app_id
    if sys.platform != "win32":
        return
    try:
        import winreg
        import shutil
        icon_path = ""
        if os.path.exists(ICON_PNG):
            local_dir = os.path.join(
                os.environ.get("LOCALAPPDATA", BASE_DIR), "UGCTracker45s")
            os.makedirs(local_dir, exist_ok=True)
            icon_path = os.path.join(local_dir, "icon.png")
            shutil.copyfile(ICON_PNG, icon_path)
        with winreg.CreateKey(
                winreg.HKEY_CURRENT_USER,
                rf"Software\Classes\AppUserModelId\{APP_ID}") as key:
            winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
            if icon_path:
                winreg.SetValueEx(key, "IconUri", 0, winreg.REG_SZ, icon_path)
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        except Exception:
            pass
        _toast_app_id = APP_ID
    except (OSError, ImportError):
        _toast_app_id = POWERSHELL_APP_ID


def _sound_path():
    """Som a tocar: o .wav custom do usuário se existir, senão o padrão."""
    custom = config.get("sound_file")
    if custom and os.path.exists(custom):
        return custom
    return SALE_SOUND


def play_sale_sound():
    """Toca o som de nova venda de forma assíncrona (custom ou padrão)."""
    if sys.platform != "win32":
        return
    try:
        import winsound
        path = _sound_path()
        if os.path.exists(path):
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            winsound.MessageBeep()
    except Exception:
        pass


def set_sound_file(path):
    """Define um .wav próprio p/ novas vendas; "" restaura o padrão."""
    if not path:
        config["sound_file"] = ""
        save_config()
        return {"ok": True, "sound_name": ""}
    if not (isinstance(path, str) and path.lower().endswith(".wav")
            and os.path.exists(path)):
        return {"ok": False, "reason": "invalid_wav"}
    config["sound_file"] = path
    save_config()
    return {"ok": True, "sound_name": os.path.basename(path)}


def _notify_log(msg):
    """Registra falhas de toast num log (antes eram engolidas em silêncio)."""
    try:
        local_dir = os.path.join(
            os.environ.get("LOCALAPPDATA", BASE_DIR), "UGCTracker45s")
        os.makedirs(local_dir, exist_ok=True)
        with open(os.path.join(local_dir, "notify_debug.log"),
                  "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} {msg}\n")
    except Exception:
        pass


def show_windows_notification(title, message):
    """Toast nativo do Windows (sempre silencioso; o som de venda é tocado à
    parte por play_sale_sound, respeitando a opção 'Som em novas vendas').

    Roda numa thread DEDICADA e limpa: quando chamado direto da thread de
    trabalho do pywebview (que carrega o apartamento COM do WebView2) o
    notifier.show() não lançava erro mas o toast era descartado em silêncio —
    por isso só a notificação in-app e o som chegavam. Uma thread nova pega um
    apartamento COM limpo (MTA) e entrega o toast; fica viva ~2 s porque a
    plataforma de notificação precisa do thread vivo para concluir a entrega."""
    if sys.platform != "win32":
        return
    from xml.sax.saxutils import escape
    toast_xml = (
        "<toast><visual><binding template='ToastGeneric'>"
        f"<text>{escape(title)}</text><text>{escape(message)}</text>"
        "</binding></visual><audio silent='true'/></toast>"
    )
    app_id = _toast_app_id

    def _worker():
        try:
            from winrt.windows.data.xml.dom import XmlDocument
            from winrt.windows.ui.notifications import (
                ToastNotification, ToastNotificationManager,
            )
            document = XmlDocument()
            document.load_xml(toast_xml)
            notifier = ToastNotificationManager.create_toast_notifier(app_id)
            notifier.show(ToastNotification(document))
            time.sleep(2)
        except Exception as e:
            _notify_log(f"toast FAIL (app_id={app_id!r}): {type(e).__name__}: {e}")

    threading.Thread(target=_worker, daemon=True).start()


def notify_new_sales(records):
    """Um toast por venda nova; um resumo quando são várias de uma vez."""
    if sys.platform != "win32" or not records:
        return
    pt = config.get("language") != "en"
    fmt = (lambda v: f"{v:,}".replace(",", ".")) if pt else (lambda v: f"{v:,}")
    if len(records) == 1:
        r = records[0]
        title = "Nova venda! 💸" if pt else "New sale! 💸"
        tpl = config.get("notify_msg")
        if tpl:
            body = tpl.replace("{item}", str(r["item"])).replace(
                "{amount}", fmt(r["amount"]))
        else:
            body = f"{r['item']} · +{fmt(r['amount'])} Robux"
        show_windows_notification(title, body)
    else:
        total = sum(r["amount"] for r in records)
        title = (f"{len(records)} novas vendas" if pt
                 else f"{len(records)} new sales")
        body = (f"+{fmt(total)} Robux no total" if pt
                else f"+{fmt(total)} Robux total")
        show_windows_notification(title, body)


def test_notification():
    """Dispara um toast (+ som, se ligado) de teste pelo MESMO caminho das
    vendas reais, para o usuário validar as notificações na hora."""
    if sys.platform != "win32":
        return {"ok": False, "reason": "not_windows"}
    register_notification_app()
    pt = config.get("language") != "en"
    title = "Notificação de teste 🔔" if pt else "Test notification 🔔"
    tpl = config.get("notify_msg")
    if tpl:  # pré-visualiza a mensagem custom com valores de exemplo
        amt = "250" if pt else "250"
        body = tpl.replace("{item}", "Dark Red Beanie").replace("{amount}", amt)
    else:
        body = ("Se você vê isto, as notificações do Windows funcionam!" if pt
                else "If you can see this, Windows notifications work!")
    show_windows_notification(title, body)
    if config.get("sound"):
        play_sale_sound()
    return {"ok": True}


# =========================== resumo diário ==================================

def _day_stats(records, day):
    """Totais de um único dia (objeto date, horário local)."""
    sales = revenue = 0
    per_item = {}
    for r in records:
        if r["created"].astimezone().date() == day:
            sales += 1
            revenue += r["amount"]
            per_item[r["item"]] = per_item.get(r["item"], 0) + r["amount"]
    top = max(per_item.items(), key=lambda kv: kv[1])[0] if per_item else ""
    return sales, revenue, top


def _summary_body(sales, revenue, top, pt):
    if not sales:
        return "Nenhuma venda." if pt else "No sales."
    rev = f"{revenue:,}".replace(",", ".") if pt else f"{revenue:,}"
    unit = "venda" if sales == 1 else "vendas"
    body = (f"{sales} {unit} · +{rev} Robux" if pt
            else f"{sales} sale{'' if sales == 1 else 's'} · +{rev} Robux")
    if top:
        body += f" · 🔥 {top}"
    return body


def _fire_summary(day, label_today=False):
    """Mostra a notificação de resumo de um dia (toast + som) e devolve o payload."""
    records = _state.get("records") or []
    sales, revenue, top = _day_stats(records, day)
    pt = config.get("language") != "en"
    if label_today:
        title = "Resumo de hoje 📊" if pt else "Today's summary 📊"
    else:
        title = "Resumo de ontem 📊" if pt else "Yesterday's summary 📊"
    body = _summary_body(sales, revenue, top, pt)
    show_windows_notification(title, body)
    if config.get("sound"):
        play_sale_sound()
    return {"sales": sales, "revenue": revenue, "top": top,
            "title": title, "body": body}


def maybe_daily_summary():
    """Chamado nos refresh ao vivo: se virou o dia desde o último resumo,
    notifica o resumo do dia que terminou. Devolve o payload ou None."""
    if not config.get("daily_summary"):
        return None
    today = datetime.now().astimezone().date()
    last = config.get("last_summary_date") or ""
    if not last:  # 1ª vez: não resume dias anteriores ao recurso; começa amanhã
        config["last_summary_date"] = today.isoformat()
        save_config()
        return None
    try:
        last_d = date.fromisoformat(last)
    except ValueError:
        last_d = today
    yesterday = today - timedelta(days=1)
    if yesterday <= last_d:
        return None
    config["last_summary_date"] = yesterday.isoformat()
    save_config()
    records = _state.get("records") or []
    sales, _, _ = _day_stats(records, yesterday)
    if not sales:          # não incomoda com "0 vendas"; só avança a data
        return None
    return _fire_summary(yesterday)


def preview_daily_summary():
    """Mostra agora o resumo de HOJE (botão de teste nas Configurações)."""
    if sys.platform != "win32":
        return {"ok": False, "reason": "not_windows"}
    register_notification_app()
    today = datetime.now().astimezone().date()
    out = _fire_summary(today, label_today=True)
    out["ok"] = True
    return out


# ============================ marcos e conquistas ===========================

ACHIEVEMENTS = [
    {"id": "rev1k",   "metric": "revenue",  "n": 1000},
    {"id": "rev10k",  "metric": "revenue",  "n": 10000},
    {"id": "rev50k",  "metric": "revenue",  "n": 50000},
    {"id": "rev100k", "metric": "revenue",  "n": 100000},
    {"id": "rev250k", "metric": "revenue",  "n": 250000},
    {"id": "rev500k", "metric": "revenue",  "n": 500000},
    {"id": "rev1m",   "metric": "revenue",  "n": 1000000},
    {"id": "sale10",  "metric": "sales",    "n": 10},
    {"id": "sale50",  "metric": "sales",    "n": 50},
    {"id": "sale100", "metric": "sales",    "n": 100},
    {"id": "sale250", "metric": "sales",    "n": 250},
    {"id": "sale500", "metric": "sales",    "n": 500},
    {"id": "sale1k",  "metric": "sales",    "n": 1000},
    {"id": "sale2k5", "metric": "sales",    "n": 2500},
    {"id": "sale5k",  "metric": "sales",    "n": 5000},
    {"id": "sale10k", "metric": "sales",    "n": 10000},
    {"id": "item5",   "metric": "items",    "n": 5},
    {"id": "item10",  "metric": "items",    "n": 10},
    {"id": "item25",  "metric": "items",    "n": 25},
    {"id": "item50",  "metric": "items",    "n": 50},
    {"id": "item100", "metric": "items",    "n": 100},
    {"id": "buyer10", "metric": "buyers",   "n": 10},
    {"id": "buyer50", "metric": "buyers",   "n": 50},
    {"id": "buyer100","metric": "buyers",   "n": 100},
    {"id": "buyer500","metric": "buyers",   "n": 500},
    {"id": "days7",   "metric": "days",     "n": 7},
    {"id": "days30",  "metric": "days",     "n": 30},
    {"id": "days100", "metric": "days",     "n": 100},
    {"id": "days365", "metric": "days",     "n": 365},
    {"id": "day1k",   "metric": "best_day", "n": 1000},
    {"id": "day5k",   "metric": "best_day", "n": 5000},
    {"id": "day10k",  "metric": "best_day", "n": 10000},
    {"id": "day25k",  "metric": "best_day", "n": 25000},
    {"id": "day50k",  "metric": "best_day", "n": 50000},
    {"id": "mem10",   "metric": "members",  "n": 10},
    {"id": "mem100",  "metric": "members",  "n": 100},
    {"id": "mem500",  "metric": "members",  "n": 500},
    {"id": "mem1k",   "metric": "members",  "n": 1000},
    {"id": "mem5k",   "metric": "members",  "n": 5000},
    {"id": "mem10k",  "metric": "members",  "n": 10000},
    {"id": "mem50k",  "metric": "members",  "n": 50000},
    {"id": "mem100k", "metric": "members",  "n": 100000},
]


def lifetime_stats():
    """Totais vitalícios (todas as fontes do histórico SQLite)."""
    out = {"revenue": 0, "sales": 0, "items": 0, "best_day": 0,
           "buyers": 0, "days": 0, "members": config.get("group_members") or 0}
    try:
        conn = _db()
        row = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(amount),0), COUNT(DISTINCT item), "
            "COUNT(DISTINCT CASE WHEN buyer<>'' THEN buyer END) "
            "FROM sales").fetchone()
        out["sales"], out["revenue"], out["items"], out["buyers"] = (
            row[0] or 0, row[1] or 0, row[2] or 0, row[3] or 0)
        rows = conn.execute("SELECT created, amount FROM sales").fetchall()
        conn.close()
    except sqlite3.Error:
        return out
    by_day = {}
    for created, amount in rows:
        d = parse_created(created).astimezone().date()
        by_day[d] = by_day.get(d, 0) + amount
    out["best_day"] = max(by_day.values()) if by_day else 0
    out["days"] = len(by_day)
    return out


def _ach_label(a, pt):
    n = f"{a['n']:,}".replace(",", ".") if pt else f"{a['n']:,}"
    if a["metric"] == "revenue":
        return f"{n} Robux em vendas" if pt else f"{n} Robux in sales"
    if a["metric"] == "sales":
        return f"{n} vendas" if pt else f"{n} sales"
    if a["metric"] == "items":
        return f"{n} itens diferentes" if pt else f"{n} different items"
    if a["metric"] == "buyers":
        return f"{n} compradores" if pt else f"{n} buyers"
    if a["metric"] == "days":
        return f"{n} dias vendendo" if pt else f"{n} days selling"
    if a["metric"] == "members":
        return f"{n} membros no grupo" if pt else f"{n} group members"
    if a["metric"] == "best_day":
        return f"{n} Robux num dia" if pt else f"{n} Robux in a day"
    return ""


def achievements_state():
    """Lista das conquistas com valor atual, se desbloqueou e progresso."""
    stats = lifetime_stats()
    out = []
    for a in ACHIEVEMENTS:
        val = stats.get(a["metric"], 0)
        out.append({
            "id": a["id"], "metric": a["metric"], "n": a["n"],
            "value": val, "unlocked": val >= a["n"],
            "pct": min(100, round(val / a["n"] * 100)) if a["n"] else 100,
        })
    return {"stats": stats, "list": out}


def check_achievements():
    """Nos refresh ao vivo: detecta conquistas recém-desbloqueadas, celebra
    (notificação) e devolve a lista das novas. 1ª vez adota o estado atual sem
    celebrar (não dispara tudo de uma vez)."""
    stats = lifetime_stats()
    unlocked = [a["id"] for a in ACHIEVEMENTS
                if stats.get(a["metric"], 0) >= a["n"]]
    sig = ",".join(a["id"] for a in ACHIEVEMENTS)   # assinatura do conjunto atual
    prev = config.get("achieved")
    # 1ª vez, OU a lista de conquistas mudou (nova versão): adota o estado atual
    # sem celebrar, pra não disparar um monte de notificações de uma vez.
    if prev is None or config.get("achieved_sig") != sig:
        config["achieved"] = unlocked
        config["achieved_sig"] = sig
        save_config()
        return []
    prev_set = set(prev)
    new = [a for a in ACHIEVEMENTS
           if a["id"] in unlocked and a["id"] not in prev_set]
    if not new:
        return []
    config["achieved"] = unlocked
    config["achieved_sig"] = sig
    save_config()
    pt = config.get("language") != "en"
    for a in new:
        title = "Conquista desbloqueada! 🏆" if pt else "Achievement unlocked! 🏆"
        show_windows_notification(title, _ach_label(a, pt))
    if config.get("sound"):
        play_sale_sound()
    return [{"id": a["id"], "metric": a["metric"], "n": a["n"]} for a in new]


# ======================= iniciar junto com o Windows ========================

_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_RUN_NAME = APP_NAME


def _startup_target():
    """Comando a lançar no logon. Só faz sentido no app empacotado (frozen);
    em dev apontaria para o python.exe, então não registramos."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    return None


def startup_enabled():
    """True se o app está registrado para abrir no logon do Windows."""
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY) as key:
            winreg.QueryValueEx(key, _RUN_NAME)
        return True
    except OSError:
        return False


def set_startup(enabled):
    r"""Liga/desliga o início automático no logon (HKCU\...\Run)."""
    if sys.platform != "win32":
        return {"ok": False, "reason": "not_windows"}
    target = _startup_target()
    if enabled and not target:
        return {"ok": False, "reason": "not_frozen"}  # dev: sem exe para lançar
    try:
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _RUN_KEY) as key:
            if enabled:
                winreg.SetValueEx(key, _RUN_NAME, 0, winreg.REG_SZ, target)
            else:
                try:
                    winreg.DeleteValue(key, _RUN_NAME)
                except OSError:
                    pass
        return {"ok": True, "enabled": bool(enabled)}
    except OSError as e:
        return {"ok": False, "reason": str(e)}


def sources_split(records, period, start=None, end=None):
    """Quanto cada fonte contribuiu (vendas/receita) no período — p/ a visão
    'Todas (somadas)'. Usa a tag _src dos registros. Ordenado por receita."""
    _, win_start, win_end = window_bounds(period, start, end)
    agg = {}
    for r in records:
        if win_start <= r["created"].astimezone() <= win_end and r.get("_src"):
            a = agg.setdefault(r["_src"], {"sales": 0, "revenue": 0})
            a["sales"] += 1
            a["revenue"] += r["amount"]
    total = sum(a["revenue"] for a in agg.values())
    out = []
    for s in _sources:
        k = _source_key(s)
        a = agg.get(k)
        if not a:
            continue
        out.append({
            "key": k, "label": s.get("label") or s.get("name") or k,
            "color": s.get("color") or "", "icon": s.get("icon"),
            "sales": a["sales"], "revenue": a["revenue"],
            "pct": round(a["revenue"] / total * 100) if total else 0,
        })
    out.sort(key=lambda x: x["revenue"], reverse=True)
    return out


def build_dashboard(period, alert=False, refetch=True, start=None, end=None):
    """Monta o painel. refetch=False reaproveita o cache (troca de período é
    instantânea); só re-busca na API no refresh manual/automático. start/end
    ('YYYY-MM-DD') ativam um intervalo de datas customizado."""
    custom = bool(start and end)
    if not custom and period not in PERIOD_DAYS and period != "all":
        period = "30d"
    if not _any_connected():
        return {"error": "not_connected"}

    new_sales = []
    daily_summary = None
    new_achievements = []
    if refetch or not _state.get("records"):
        err = refresh_all()
        if err:
            return {"error": err}
        thumbs = _state.get("thumbs", {})
        new_records = _state.get("new_records", [])
        if alert and new_records:
            _send_webhooks(new_records)
            if config.get("sound"):
                play_sale_sound()
            if config.get("toast"):
                notify_new_sales(new_records)
            new_sales = [{
                "item": r["item"], "amount": r["amount"], "buyer": r["buyer"],
                "thumb": thumbs.get(r["item_id"]) if r["item_id"] else None,
            } for r in sorted(new_records, key=lambda x: x["created"])]
        if alert:
            daily_summary = maybe_daily_summary()
            new_achievements = check_achievements()

    records = _state.get("records") or []
    pending = _state.get("pending", 0)
    balance = _state.get("balance")
    name2id = _state.get("name2id", {})
    thumbs = _state.get("thumbs", {})
    details = _state.get("details", {})

    cur, prev, top = summarize(records, period, start, end)
    avg = round(cur["revenue"] / cur["sales"]) if cur["sales"] else 0
    breakdown = revenue_breakdown(cur["revenue"])
    ins = insights(records, period, start, end)
    feed = sorted(records, key=lambda x: x["created"], reverse=True)[:FEED_VIEW]

    top_items = [_item_payload(n, v, name2id, thumbs, details)
                 for n, v in top[:TABLE_LIMIT]]

    sell = max(top, key=lambda kv: (kv[1]["sales"], kv[1]["revenue"])) if top else None
    gross = top[0] if top else None
    highlights = {
        "selling": _item_payload(sell[0], sell[1], name2id, thumbs, details)
        if sell else None,
        "grossing": _item_payload(gross[0], gross[1], name2id, thumbs, details)
        if gross else None,
    }

    feed_items = [{
        "item": r["item"], "assetId": r["item_id"],
        "created": r["created"].isoformat(), "buyer": r["buyer"],
        "pending": r["pending"], "amount": r["amount"],
        "thumb": thumbs.get(r["item_id"]) if r["item_id"] else None,
    } for r in feed]

    # divisão por fonte só faz sentido na visão somada com 2+ fontes
    split = (sources_split(records, period, start, end)
             if _active == "all" and len(_active_keys()) > 1 else [])

    return {
        "connected": True,
        "user": _state.get("user"),
        "period": "custom" if custom else period,
        "range": {"start": start, "end": end} if custom else None,
        "updatedAt": datetime.now().isoformat(),
        "kpis": {
            "balance": balance, "pending": pending,
            "revenue": cur["revenue"], "sales": cur["sales"], "items": cur["items"],
            "dRevenue": delta_pct(cur["revenue"], prev["revenue"]) if prev.get("valid") else None,
            "dSales": delta_pct(cur["sales"], prev["sales"]) if prev.get("valid") else None,
        },
        "metrics": {
            "avg": avg,
            "net": breakdown["net"], "gross": breakdown["gross"],
            "fee": breakdown["fee"], "keepPct": breakdown["keepPct"],
            "bestDay": ins["bestDay"], "stale": ins["stale"],
        },
        "highlights": highlights,
        "top": top_items,
        "feed": feed_items,
        "chart": _chart_data(records),
        "sourcesSplit": split,
        "newSales": new_sales,
        "dailySummary": daily_summary,
        "newAchievements": new_achievements,
    }


def _send_webhooks(records):
    url = (config.get("webhook_url") or "").strip()
    if not (url and WEBHOOK_PATTERN.match(url)):
        return
    for r in records[:10]:
        try:
            requests.post(url, json={"embeds": [{
                "title": "Nova venda — UGC Tracker 45s",
                "description": f"**{r['item']}**\n+{r['amount']} Robux",
                "color": 3129750,
            }]}, timeout=8)
        except requests.RequestException:
            pass


def export_csv_text():
    records = _state.get("records") or []
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["data", "item", "comprador", "robux", "pendente"])
    for r in sorted(records, key=lambda x: x["created"], reverse=True):
        w.writerow([r["created"].astimezone().strftime("%Y-%m-%d %H:%M"),
                    r["item"], r["buyer"], r["amount"],
                    "sim" if r["pending"] else "nao"])
    return buf.getvalue()


def item_detail(item_id):
    """Detalhe de um item (do histórico em cache): totais, datas e série diária."""
    try:
        item_id = int(item_id)
    except (ValueError, TypeError):
        return {"error": "bad_id"}
    rows = [r for r in (_state.get("records") or []) if r.get("item_id") == item_id]
    if not rows:
        return {"error": "not_found"}
    sales = len(rows)
    revenue = sum(r["amount"] for r in rows)
    det = (_state.get("details") or {}).get(str(item_id), {})
    thumbs = _state.get("thumbs") or {}
    first = min(r["created"] for r in rows)
    last = max(r["created"] for r in rows)
    return {
        "assetId": item_id,
        "name": rows[0]["item"],
        "type": det.get("type") or "",
        "category": det.get("category") or "",
        "created": det.get("created") or "",
        "thumb": thumbs.get(item_id),
        "sales": sales,
        "revenue": revenue,
        "avg": round(revenue / sales) if sales else 0,
        "pendingAmount": sum(r["amount"] for r in rows if r["pending"]),
        "pendingSales": sum(1 for r in rows if r["pending"]),
        "first": first.isoformat(),
        "last": last.isoformat(),
        "chart": _chart_single(rows),
    }


# ================================ conexão ====================================

def init():
    load_config()
    _load_sources()
    global _active
    # fonte padrão (se definida) manda ao iniciar; senão, a última usada
    _active = config.get("default_source") or config.get("active_source") or "all"
    config["active_source"] = _active
    changed = False
    for s in _sources:
        if not s["cookie"]:
            s["error"] = "cookie"
            continue
        try:
            u = fetch_whoami(s["cookie"])
            s["user"] = u
            s["connected"] = True
            s["error"] = None
            if s["owner_type"] == "user" and not s["owner_id"]:
                s["owner_id"] = str(u["id"])      # resolve a conta migrada
                changed = True
        except Exception:
            s["connected"] = False
            s["error"] = "cookie"
    bad = [s for s in _sources if not _source_key(s)]   # conta pessoal sem id
    if bad:
        _sources[:] = [s for s in _sources if _source_key(s)]
        changed = True
    had_colorless = any(not s.get("color") for s in _sources)
    _enrich_sources()                          # nome real do grupo, ícone e cor
    for s in _sources:                         # migra rótulo antigo "Grupo <id>"
        old = f"Grupo {s['owner_id']}" if s["owner_type"] == "group" else ""
        if (not s["label"] or s["label"] == old) and s.get("name") \
                and s["label"] != s["name"]:
            s["label"] = s["name"]
            changed = True
    if had_colorless:
        changed = True
    keys = {_source_key(s) for s in _sources}
    if _active != "all" and _active not in keys:
        _active = "all"
        config["active_source"] = "all"
        changed = True
    if changed:
        _persist_sources()
    register_notification_app()


def source_preview(cookie):
    """Valida o cookie e devolve a conta + os grupos dela, p/ o usuário escolher
    o que rastrear ao adicionar uma fonte."""
    cookie = (cookie or "").strip()
    if not cookie:
        return {"error": "empty"}
    try:
        user = fetch_whoami(cookie)
    except PermissionError:
        return {"error": "cookie"}
    except requests.RequestException:
        return {"error": "network"}
    groups = fetch_user_groups(cookie, user["id"])
    existing = {_source_key(s) for s in _sources}
    ukey = owner_key("user", user["id"])
    return {
        "ok": True, "user": user,
        "userKey": ukey, "userAdded": ukey in existing,
        "groups": [{"id": g["id"], "name": g["name"], "isOwner": g["isOwner"],
                    "key": owner_key("group", g["id"]),
                    "added": owner_key("group", g["id"]) in existing}
                   for g in groups],
    }


def add_sources(cookie, picks):
    """picks = [{owner_type, owner_id, label?}]. Cada um vira (ou atualiza) uma
    fonte com o cookie informado — guardado criptografado por fonte (DPAPI)."""
    cookie = (cookie or "").strip()
    if not cookie or not isinstance(picks, list):
        return {"error": "empty"}
    try:
        user = fetch_whoami(cookie)
    except PermissionError:
        return {"error": "cookie"}
    except requests.RequestException:
        return {"error": "network"}
    enc = secret_store(cookie)
    added = 0
    for p in picks:
        if not isinstance(p, dict):
            continue
        ot = p.get("owner_type")
        oid = str(p.get("owner_id") or "").strip()
        if ot not in ("user", "group") or not oid:
            continue
        if ot == "group":
            default = fetch_group_name(oid, cookie) or _default_label(ot, oid, user)
        else:
            default = _default_label(ot, oid, user)
        label = (p.get("label") or "").strip() or default
        key = owner_key(ot, oid)
        ex = next((s for s in _sources if _source_key(s) == key), None)
        if ex:
            ex.update({"label": label, "name": default, "cookie_enc": enc,
                       "cookie": cookie, "connected": True, "error": None})
            if ot == "user":
                ex["user"] = user
        else:
            _sources.append({
                "label": label, "name": default, "owner_type": ot, "owner_id": oid,
                "cookie_enc": enc, "cookie": cookie, "color": "", "icon": None,
                "user": user if ot == "user" else None,
                "connected": True, "error": None})
        added += 1
    if added:
        _enrich_sources()
        _persist_sources()
    return {"ok": True, "added": added, "sources": list_sources()}


def remove_source(key):
    global _active
    key = str(key or "")
    before = len(_sources)
    _sources[:] = [s for s in _sources if _source_key(s) != key]
    _live.pop(key, None)
    if _active == key:
        _active = "all"
        config["active_source"] = "all"
    _persist_sources()
    _rebuild_state()
    return {"ok": True, "removed": before - len(_sources),
            "active": _active, "sources": list_sources()}


def rename_sources(items):
    """items = [{key, label}] — aplica os rótulos editados nas Configurações."""
    if not isinstance(items, list):
        return {"ok": False}
    labels = {str(i.get("key")): (i.get("label") or "").strip()
              for i in items if isinstance(i, dict) and i.get("key")}
    for s in _sources:
        k = _source_key(s)
        if labels.get(k):
            s["label"] = labels[k]
    _persist_sources()
    return {"ok": True, "sources": list_sources()}


def set_source_color(key, color):
    """Troca a cor de uma fonte (precisa ser uma da paleta SOURCE_COLORS)."""
    key, color = str(key or ""), str(color or "")
    if color not in SOURCE_COLORS:
        return {"ok": False}
    for s in _sources:
        if _source_key(s) == key:
            s["color"] = color
    _persist_sources()
    return {"ok": True, "sources": list_sources()}


def reconnect_source(key, cookie):
    """Atualiza o cookie de UMA fonte existente (reconectar quando expira ou
    muda). Valida que o cookie serve pra essa fonte antes de aplicar."""
    key = str(key or "")
    cookie = (cookie or "").strip()
    s = next((x for x in _sources if _source_key(x) == key), None)
    if not s:
        return {"error": "not_found"}
    if not cookie:
        return {"error": "empty"}
    try:
        user = fetch_whoami(cookie)
    except PermissionError:
        return {"error": "cookie"}
    except requests.RequestException:
        return {"error": "network"}
    if s["owner_type"] == "user":
        if str(user["id"]) != str(s["owner_id"]):
            return {"error": "mismatch"}
    else:  # grupo: o cookie precisa ter acesso ao grupo
        groups = fetch_user_groups(cookie, user["id"])
        if not any(str(g["id"]) == str(s["owner_id"]) for g in groups):
            return {"error": "mismatch"}
    s.update({"cookie_enc": secret_store(cookie), "cookie": cookie,
              "connected": True, "error": None})
    if s["owner_type"] == "user":
        s["user"] = user
    _persist_sources()
    _rebuild_state()
    return {"ok": True, "sources": list_sources()}


def reorder_sources(keys):
    """Reordena as fontes conforme a lista de chaves (as não citadas vão ao fim,
    na ordem atual). Afeta o chip, o menu, as Configurações e a divisão."""
    if not isinstance(keys, list):
        return {"ok": False}
    order = [str(k) for k in keys]
    rank = {k: i for i, k in enumerate(order)}
    _sources.sort(key=lambda s: rank.get(_source_key(s), len(order)))
    _persist_sources()
    return {"ok": True, "sources": list_sources()}


def set_default_source(key):
    """Define a fonte aberta ao iniciar o app. "" limpa (volta a usar a última
    usada); "all" ou uma chave de fonte fixam a visão inicial."""
    key = str(key or "")
    keys = {_source_key(s) for s in _sources}
    if key and key != "all" and key not in keys:
        return {"ok": False}
    config["default_source"] = key
    save_config()
    return {"ok": True, "default_source": key}


def compare_sources(period="30d", start=None, end=None):
    """KPIs por fonte no período, lado a lado — pra comparar fontes entre si.
    Usa o histórico local (sem rede) e o saldo/a-liberar de _live."""
    if not start and not end and period not in PERIOD_DAYS and period != "all":
        period = "30d"
    out = []
    for s in _sources:
        k = _source_key(s)
        if not k:
            continue
        recs = history_load(k)
        cur, _, _ = summarize(recs, period, start, end)
        live = _live.get(k, {})
        out.append({
            "key": k, "label": s.get("label") or s.get("name") or k,
            "color": s.get("color") or "", "icon": s.get("icon"),
            "owner_type": s["owner_type"],
            "connected": bool(s.get("connected")), "error": s.get("error"),
            "balance": live.get("balance"), "pending": live.get("pending", 0),
            "revenue": cur["revenue"], "sales": cur["sales"], "items": cur["items"],
            "avg": round(cur["revenue"] / cur["sales"]) if cur["sales"] else 0,
        })
    return {"ok": True, "period": period, "sources": out}


def calendar_month(year, month):
    """Ganhos por dia do mês (visão ativa), pro calendário tipo PnL. Usa os
    registros já carregados em _state (sem rede). Dias sem venda ficam vazios."""
    from calendar import monthrange
    from datetime import date, timedelta
    now = datetime.now()
    try:
        year, month = int(year), int(month)
    except (TypeError, ValueError):
        year, month = now.year, now.month
    if not (1 <= month <= 12):
        year, month = now.year, now.month
    records = _state.get("records") or []
    days, day_set = {}, set()
    first = last = None
    for r in records:
        local = r["created"].astimezone()
        dd = local.date()
        day_set.add(dd)
        if first is None or dd < first:
            first = dd
        if last is None or dd > last:
            last = dd
        if local.year == year and local.month == month:
            a = days.setdefault(local.day, {"revenue": 0, "sales": 0})
            a["revenue"] += r["amount"]
            a["sales"] += 1
    ndays = monthrange(year, month)[1]
    best = max(days.items(), key=lambda kv: kv[1]["revenue"], default=None)
    best_streak = run = 0                      # maior sequência de dias com venda no mês
    for d in range(1, ndays + 1):
        if d in days:
            run += 1
            best_streak = max(best_streak, run)
        else:
            run = 0
    today = date.today()                       # streak atual: dias seguidos com venda até hoje
    cur_end = today if today in day_set else today - timedelta(days=1)
    cur_streak, d = 0, cur_end
    while d in day_set:
        cur_streak += 1
        d -= timedelta(days=1)
    ym = lambda dt: f"{dt.year:04d}-{dt.month:02d}"
    return {
        "ok": True, "year": year, "month": month,
        "days": {str(k): v for k, v in days.items()},
        "firstWeekday": date(year, month, 1).weekday(),   # 0=segunda ... 6=domingo
        "daysInMonth": ndays,
        "totalRevenue": sum(v["revenue"] for v in days.values()),
        "totalSales": sum(v["sales"] for v in days.values()),
        "daysWithSales": len(days),
        "bestDay": {"day": best[0], "revenue": best[1]["revenue"]} if best else None,
        "currentStreak": cur_streak, "bestStreak": best_streak,
        "minMonth": ym(first) if first else ym(today),
        "maxMonth": ym(today),
        "today": {"year": today.year, "month": today.month, "day": today.day},
        "source": _active,
    }


def calendar_day(year, month, day):
    """Detalhe de um dia do calendário: total, nº de vendas e itens vendidos
    (nome, qtd, receita, thumb) — da visão ativa, do histórico já em _state."""
    try:
        year, month, day = int(year), int(month), int(day)
    except (TypeError, ValueError):
        return {"ok": False}
    records = _state.get("records") or []
    thumbs = _state.get("thumbs", {})
    sel = [r for r in records
           if (lambda d: d.year == year and d.month == month and d.day == day)
           (r["created"].astimezone())]
    per_item = {}
    for r in sel:
        it = per_item.setdefault(r["item"],
                                 {"sales": 0, "revenue": 0, "item_id": r["item_id"]})
        it["sales"] += 1
        it["revenue"] += r["amount"]
    items = sorted(
        ({"name": n, "assetId": v["item_id"], "sales": v["sales"],
          "revenue": v["revenue"],
          "thumb": thumbs.get(v["item_id"]) if v["item_id"] else None}
         for n, v in per_item.items()),
        key=lambda x: x["revenue"], reverse=True)
    return {
        "ok": True, "year": year, "month": month, "day": day,
        "revenue": sum(r["amount"] for r in sel), "sales": len(sel),
        "itemCount": len(per_item), "items": items,
    }


def set_currency(value):
    """Alterna a moeda exibida: "robux" ou "brl" (reais). Só muda a exibição;
    os dados ficam sempre em Robux. Persiste no config."""
    value = "brl" if str(value) == "brl" else "robux"
    config["currency"] = value
    save_config()
    return {"ok": True, "currency": value}


def set_ui_pref(key, value):
    """Salva uma preferencia de layout: sidebar_collapsed (bool) ou last_view (str)."""
    key = str(key)
    if key == "sidebar_collapsed":
        config["sidebar_collapsed"] = bool(value)
    elif key == "last_view":
        v = str(value)
        config["last_view"] = v if v in ("painel", "itens", "vendas") else "painel"
    else:
        return {"ok": False}
    save_config()
    return {"ok": True}


def set_active(key):
    global _active
    key = str(key or "all")
    keys = {_source_key(s) for s in _sources}
    if key != "all" and key not in keys:
        key = "all"
    _active = key
    config["active_source"] = key
    save_config()
    _rebuild_state()
    return {"ok": True, "active": _active}


def disconnect():
    """Remove TODAS as fontes (o histórico local é preservado no SQLite)."""
    global _active
    _sources.clear()
    _live.clear()
    _active = "all"
    config["sources"] = []
    config["active_source"] = "all"
    save_config()
    _state.update({"records": [], "new_records": [], "user": None,
                   "connected": False, "pending": 0, "balance": None,
                   "name2id": {}, "thumbs": {}, "details": {}})
    return {"ok": True}


def safe_config():
    return {
        "language": config["language"],
        "theme": config["theme"],
        "auto_refresh": config["auto_refresh"],
        "interval": config["interval"],
        "sound": config["sound"],
        "toast": config["toast"],
        "has_webhook": bool(config["webhook_url"]),
        "webhook_url": config["webhook_url"],
        "sources": list_sources(),
        "active_source": _active,
        "default_source": config.get("default_source") or "",
        "currency": config.get("currency") or "robux",
        "sidebar_collapsed": bool(config.get("sidebar_collapsed", False)),
        "last_view": config.get("last_view") or "painel",
        "brl_rate": BRL_PER_1K / 1000.0,
        "accent": config.get("accent") or "",
        "daily_summary": bool(config.get("daily_summary", True)),
        "notify_msg": config.get("notify_msg") or "",
        "sound_file": config.get("sound_file") or "",
        "sound_name": os.path.basename(config["sound_file"]) if config.get("sound_file") else "",
        "start_with_windows": startup_enabled(),
        "source_colors": list(SOURCE_COLORS),
        "connected": _any_connected(),
        "user": _state.get("user"),
        "version": APP_VERSION,
    }


def set_config(patch):
    if not isinstance(patch, dict):
        return safe_config()
    for k in ("language", "theme", "webhook_url"):
        if k in patch and isinstance(patch[k], str):
            config[k] = patch[k]
    for k in ("auto_refresh", "sound", "toast", "daily_summary"):
        if k in patch and isinstance(patch[k], bool):
            config[k] = patch[k]
    if "accent" in patch and isinstance(patch["accent"], str):
        a = patch["accent"].strip()
        config["accent"] = a if re.fullmatch(r"#[0-9a-fA-F]{6}", a) else ""
    if "notify_msg" in patch and isinstance(patch["notify_msg"], str):
        config["notify_msg"] = patch["notify_msg"].strip()[:200]
    if "interval" in patch:
        try:
            config["interval"] = min(max(int(patch["interval"]), MIN_INTERVAL),
                                     MAX_INTERVAL)
        except (ValueError, TypeError):
            pass
    if config["language"] not in ("pt", "en"):
        config["language"] = "pt"
    if config["theme"] not in THEMES:
        config["theme"] = "green"
    save_config()
    return safe_config()


# ================================ auto-update ================================

def version_tuple(text):
    return tuple(int(p) for p in re.findall(r"\d+", text)[:3])


def check_update():
    try:
        r = requests.get(
            f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest",
            headers={"Accept": "application/vnd.github+json", "User-Agent": UA},
            timeout=10)
        if r.status_code != 200:
            return None
        d = r.json()
        tag = str(d.get("tag_name") or "")
        html = str(d.get("html_url") or "")
        if not (version_tuple(tag) and version_tuple(tag) > version_tuple(APP_VERSION)):
            return None
        if not html.startswith("https://github.com/"):
            return None
        for a in d.get("assets", []):
            n = (a.get("name") or "").lower()
            if n.endswith(".exe") and "setup" not in n and "uninstall" not in n:
                url = a.get("browser_download_url", "")
                if url.startswith("https://github.com/"):
                    return {"version": tag.lstrip("vV"), "url": url,
                            "size": a.get("size", 0), "html": html}
    except (requests.RequestException, ValueError, KeyError):
        return None
    return None


def download_update(url, size):
    if not getattr(sys, "frozen", False):
        raise RuntimeError("not frozen")
    cur = sys.executable
    folder = os.path.dirname(cur)
    new = os.path.join(folder, "update_new.exe")
    with requests.get(url, stream=True, timeout=120,
                      headers={"User-Agent": UA}) as r:
        r.raise_for_status()
        with open(new, "wb") as f:
            for chunk in r.iter_content(65536):
                if chunk:
                    f.write(chunk)
    if size and os.path.getsize(new) != size:
        os.remove(new)
        raise IOError("download incompleto")
    bat = os.path.join(folder, "update_apply.bat")
    # Troca o exe de forma robusta p/ evitar o erro "Failed to load Python DLL"
    # (erro 126 na extracao do python3XX.dll do onefile):
    #  1) tenta mover em loop ate o exe antigo soltar;
    #  2) ANTES de relancar, ESPERA O ANTIVIRUS SOLTAR o exe novo -- em vez de um
    #     tempo fixo (que nao bastava em algumas maquinas), abre o arquivo em modo
    #     EXCLUSIVO (FileShare None) num loop: so consegue quando o scan pos-escrita
    #     terminou. Enquanto o exe esta "novo/desconhecido", o Defender segura/
    #     re-escaneia a extracao do onefile e o DLL some -> erro. Depois de escaneado
    #     ("conhecido"), relancar e seguro -- por isso o dia a dia funciona.
    # PowerShell que espera a liberacao (ate ~40s), depois segue:
    wait_ps = (
        "powershell -NoProfile -ExecutionPolicy Bypass -Command "
        "\"$p='{p}'; for($i=0;$i -lt 80;$i++){{try{{"
        "$f=[IO.File]::Open($p,'Open','Read','None');$f.Close();break"
        "}}catch{{Start-Sleep -Milliseconds 500}}}}\""
    ).format(p=cur.replace("'", "''"))
    lines = [
        "@echo off",
        f'cd /d "{folder}"',
        "ping 127.0.0.1 -n 3 >nul",            # deixa o app fechar
        'set "tries=0"',
        ":retry",
        f'move /y "{new}" "{cur}" >nul 2>&1',
        "if not errorlevel 1 goto moved",
        "set /a tries+=1",
        "if %tries% geq 40 goto giveup",       # ~40s no maximo
        "ping 127.0.0.1 -n 2 >nul",            # exe ainda travado: espera e tenta de novo
        "goto retry",
        ":giveup",
        f'del "{new}" >nul 2>&1',
        'del "%~f0"',
        "exit /b",
        ":moved",
        wait_ps,                               # espera o AV terminar o scan do exe novo
        "ping 127.0.0.1 -n 2 >nul",            # folga extra
        # CAUSA RAIZ do "Failed to load Python DLL" (confirmada reproduzindo o erro):
        # o exe novo e lancado como processo-filho do app antigo (onefile) e HERDA as
        # variaveis que o bootloader do PyInstaller 6.x usa p/ sinalizar "voce ja e o
        # estagio-filho, nao extraia": _PYI_PARENT_PROCESS_LEVEL +
        # _PYI_APPLICATION_HOME_DIR (= pasta _MEI do app ANTIGO, ja APAGADA quando ele
        # fecha). Com elas setadas, o exe novo PULA a extracao e tenta carregar o
        # python3XX.dll da pasta velha -> "nao achou o modulo". Limpar TODAS antes de
        # relancar forca a extracao normal (por isso o dia a dia, ambiente limpo, sempre
        # funcionou). NB: _MEIPASS2 e obsoleto na 6.x, mantido so por seguranca.
        'set "_PYI_PARENT_PROCESS_LEVEL="',
        'set "_PYI_APPLICATION_HOME_DIR="',
        'set "_PYI_ARCHIVE_FILE="',
        'set "_PYI_ONEFILE_PARENT_PID="',
        'set "_PYI_SPLASH_IPC="',
        'set "_MEIPASS2="',
        'set "_MEIPASS="',
        f'start "" "{cur}"',
        'del "%~f0"',
    ]
    with open(bat, "w", encoding="ascii", errors="ignore") as f:
        f.write("\r\n".join(lines) + "\r\n")
    subprocess.Popen(["cmd", "/c", bat], creationflags=DETACHED)
