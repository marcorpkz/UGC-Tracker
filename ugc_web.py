"""UGC Tracker 45s — interface web (pywebview + WebView2).

Mostra a página web em uma janela nativa leve e expõe o backend (ugc_core)
para o JavaScript via a ponte js_api.
"""
import os
import sys
import threading
import webbrowser

import webview

import ugc_core as core

if getattr(sys, "frozen", False):
    WEB_DIR = os.path.join(sys._MEIPASS, "web")  # noqa: SLF001
else:
    WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")

INDEX = os.path.join(WEB_DIR, "index.html")


class Api:
    """Métodos chamados do JS via window.pywebview.api.<nome>(...)."""

    def boot(self):
        return core.safe_config()

    def source_preview(self, cookie):
        return core.source_preview(cookie)

    def add_sources(self, cookie, picks):
        return core.add_sources(cookie, picks)

    def remove_source(self, key):
        return core.remove_source(key)

    def rename_sources(self, items):
        return core.rename_sources(items)

    def set_source_color(self, key, color):
        return core.set_source_color(key, color)

    def reconnect_source(self, key, cookie):
        return core.reconnect_source(key, cookie)

    def reorder_sources(self, keys):
        return core.reorder_sources(keys)

    def set_default_source(self, key):
        return core.set_default_source(key)

    def compare_sources(self, period="30d", start=None, end=None):
        return core.compare_sources(period, start, end)

    def calendar_month(self, year, month):
        return core.calendar_month(year, month)

    def calendar_day(self, year, month, day):
        return core.calendar_day(year, month, day)

    def set_currency(self, value):
        return core.set_currency(value)

    def set_ui_pref(self, key, value):
        return core.set_ui_pref(key, value)

    def test_notification(self):
        return core.test_notification()

    def set_startup(self, enabled):
        return core.set_startup(bool(enabled))

    def pick_sound(self):
        """Abre um diálogo p/ escolher um .wav de notificação."""
        try:
            win = webview.windows[0] if webview.windows else None
            if not win:
                return {"ok": False, "reason": "no_window"}
            res = win.create_file_dialog(
                webview.OPEN_DIALOG, allow_multiple=False,
                file_types=("WAV (*.wav)",))
            if not res:
                return {"ok": False, "reason": "cancelled"}
            path = res[0] if isinstance(res, (list, tuple)) else res
            return core.set_sound_file(path)
        except Exception as e:
            return {"ok": False, "reason": str(e)}

    def reset_sound(self):
        return core.set_sound_file("")

    def preview_daily_summary(self):
        return core.preview_daily_summary()

    def achievements(self):
        return core.achievements_state()

    def save_card_png(self, data_url):
        """Salva o cartao compartilhavel (dataURL PNG) via dialogo de salvar."""
        try:
            import base64
            if "," in data_url:
                data_url = data_url.split(",", 1)[1]
            raw = base64.b64decode(data_url)
            win = webview.windows[0] if webview.windows else None
            if not win:
                return {"ok": False, "reason": "no_window"}
            res = win.create_file_dialog(
                webview.SAVE_DIALOG, save_filename="ugc-tracker-45s.png",
                file_types=("PNG (*.png)",))
            if not res:
                return {"ok": False, "reason": "cancelled"}
            path = res if isinstance(res, str) else res[0]
            if not path.lower().endswith(".png"):
                path += ".png"
            with open(path, "wb") as f:
                f.write(raw)
            return {"ok": True, "path": path}
        except Exception as e:
            return {"ok": False, "reason": str(e)}

    def set_active(self, key):
        return core.set_active(key)

    def disconnect(self):
        return core.disconnect()

    def dashboard(self, period, alert=False, refetch=True, start=None, end=None):
        try:
            return core.build_dashboard(period, alert, refetch, start, end)
        except Exception as e:  # nunca deixa a UI travada sem resposta
            return {"error": "unexpected", "detail": str(e)}

    def item_detail(self, item_id):
        try:
            return core.item_detail(item_id)
        except Exception as e:
            return {"error": "unexpected", "detail": str(e)}

    def get_settings(self):
        return core.safe_config()

    def save_settings(self, patch):
        return core.set_config(patch)

    def export_csv(self):
        return {"ok": True, "csv": core.export_csv_text()}

    def check_update(self):
        return core.check_update()

    def do_update(self, url, size):
        try:
            core.download_update(url, size or 0)
            # fecha para o .bat substituir o executável e reabrir
            for w in webview.windows:
                w.destroy()
            return {"ok": True}
        except Exception as e:
            return {"error": str(e)}

    def open_external(self, url):
        if isinstance(url, str) and url.startswith(("http://", "https://")):
            webbrowser.open(url)
        return {"ok": True}

    def is_frozen(self):
        return bool(getattr(sys, "frozen", False))


def main():
    core.init()
    api = Api()
    webview.create_window(
        core.APP_NAME,
        url=INDEX,
        js_api=api,
        width=1500,
        height=950,
        min_size=(1120, 720),
        background_color="#0A0B0D",
        text_select=False,
    )
    webview.start(http_server=True, gui="edgechromium")


if __name__ == "__main__":
    main()
