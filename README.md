<div align="center">

<img src="assets/logo.png" width="120" alt="UGC Tracker 45s">

# UGC Tracker 45s

**Track your Roblox UGC item sales in real time.**
by 45s · [@desnorte](https://www.roblox.com/users/10941553896/profile)

[⬇ Download for Windows](https://github.com/marcorpkz/UGC-Tracker/releases) · [📖 Tutorial](TUTORIAL.md) · [🔌 How to connect](#how-to-connect) · [🇧🇷 Português](#português)

<br>

<img src="docs/screenshots/01-overview.jpg" width="880" alt="UGC Tracker 45s dashboard">

</div>

---

The Roblox dashboard only refreshes item sales **once a day**. **UGC Tracker 45s** reads
your own sales history straight from Roblox and shows everything **whenever you want**, with
charts, item thumbnails, a top-items ranking and an alert on every new sale.

## Features

- **Refresh whenever you want** — a refresh button plus auto-refresh every X minutes.
- **Period KPIs** — sales, net revenue (Robux), pending balance and items sold, each compared
  to the previous period. Switch between **Today**, **7 days** and **30 days**.
- **Revenue chart** — multi-series (total + your top items) with a hover tooltip, grouping by
  **Day / Week / Month** and **7d / 14d / 30d / All** ranges; double-click a legend to isolate one item.
- **Top items** — ranked by revenue, with the item thumbnail, a bar and the sales count.
- **Recent sales** — a live feed with the item thumbnail, buyer, time and whether it's pending.
- **Real pending balance** — the "Pending Robux" value straight from your Revenue summary, the
  same number Roblox shows.
- **Sale alerts** — an on-screen toast, a sound and, if you want, a message to your
  **Discord webhook**.
- **Account or group** — reads sales from your account or from a group whose finances you can see.
- **Export CSV** — take your sales into a spreadsheet.
- **Auto-update** — the app tells you when a new version is out and updates itself in one click.
- **English and Portuguese.**

## Screenshots

<div align="center">

**Revenue chart** — total plus your top items, with a hover tooltip and 7d / 14d / 30d / All ranges.

<img src="docs/screenshots/02-chart.jpg" width="880" alt="Revenue chart with tooltip">

**Group by day, week or month** — double-click a legend item to see it alone.

<img src="docs/screenshots/04-chart-monthly.jpg" width="880" alt="Revenue chart grouped by month">

**Top items & recent sales** — ranking with thumbnails and a live sales feed.

<img src="docs/screenshots/03-table-feed.jpg" width="880" alt="Top items and recent sales">

**Settings** — account or group, auto-refresh, notifications and language.

<img src="docs/screenshots/05-settings.jpg" width="560" alt="Settings">

</div>

## How it works

Roblox has no public API that shows UGC sales in real time. The public sale counts are hidden
and usually come back zeroed or delayed. The reliable data is your **own transaction history** —
the same one under *Robux → My Transactions → Sales*, which only you can see while logged in.

That's why the app uses **your** account session code (the `.ROBLOSECURITY` cookie) to read
**your own sales**. That code:

- is pasted by you a single time;
- is stored **only on this computer**, encrypted by Windows protection (DPAPI);
- is used only to read your transactions on the official Roblox site (`economy.roblox.com`);
- is **never** sent to me, to 45s or to any other server.

> ⚠️ **Never share your `.ROBLOSECURITY` with anyone.** It grants access to your account. The
> app keeps it on your PC only. If in doubt, change your Roblox password (that invalidates the code).

## How to connect

1. Open **[roblox.com](https://www.roblox.com)** in your browser and log in to the account that owns the items.
2. Press **F12** to open the Developer Tools.
3. Go to the **Application** tab → **Cookies** → `https://www.roblox.com`.
4. Find the **`.ROBLOSECURITY`** cookie and copy its whole **value**.
5. In the app, click **Connect account**, paste the value and click **Connect**.

That's it. The app will show your sales and keep refreshing on its own. If the code expires
(when you log out or change your password), just connect again.

> If your items live in a **group**, go to **Settings → Sales source → Group**, enter the
> **group ID** and use an account with permission to see the group's finances.

## Download

Go to **[Releases](https://github.com/marcorpkz/UGC-Tracker/releases)**. There are two options:

- **`UGC Tracker 45s Setup.exe`** (recommended) — installer: creates the program folder, a
  Desktop and Start Menu shortcut, and an uninstaller (it shows up in *Add/remove programs*).
  Installs per-user, no admin needed.
- **`UGC Tracker 45s.exe`** — portable version: runs directly, no install.

Windows may warn about the `.exe` because it isn't code-signed — this is common for apps built
with PyInstaller. Click **More info → Run anyway**. The full source code is in this repository.

## Run from source

```bash
git clone https://github.com/marcorpkz/UGC-Tracker.git
cd UGC-Tracker
pip install -r requirements.txt
python ugc_web.py
```

To build the `.exe`: `pip install pyinstaller` and run `build.bat` (the file lands in `dist/`).

## Disclaimer

Unofficial tool, not affiliated with Roblox Corporation. The endpoints it uses are not
officially documented and may change. Use it with your own account and respect the Roblox
Terms of Use.

## License

MIT · © 2026 45s

---

## Português

**UGC Tracker 45s** acompanha as vendas dos seus itens UGC do Roblox em tempo real.

**[⬇ Baixar para Windows](https://github.com/marcorpkz/UGC-Tracker/releases)** · **[📖 Tutorial (em inglês)](TUTORIAL.md)**

O painel do Roblox só atualiza as vendas uma vez por dia. Este app lê o seu próprio histórico
de vendas direto do Roblox e mostra tudo **na hora que você quiser**, com gráfico, imagens dos
itens, ranking e aviso a cada venda nova.

### Recursos

- **Atualiza quando você quiser** — botão de atualizar e atualização automática a cada X minutos.
- **Indicadores do período** — vendas, receita líquida (Robux), saldo a liberar e itens vendidos,
  comparando com o período anterior. Alterne entre **Hoje**, **7 dias** e **30 dias**.
- **Gráfico de receita por dia** — multi-série: o total e os seus itens mais vendidos, dia a dia.
- **Itens mais vendidos** — ranking por receita, com a imagem do item, barra e nº de vendas.
- **Vendas recentes** — feed com imagem do item, comprador, horário e se está a liberar.
- **Saldo a liberar real** — o "Pending Robux" vindo do resumo de receita, igual ao do Roblox.
- **Avisos a cada venda** — na tela, som e, se quiser, no seu **webhook do Discord**.
- **Conta ou grupo**, **Exportar CSV**, **auto-update** e **português/inglês**.

### Como conectar

O app usa o código de sessão da **sua** conta (o cookie `.ROBLOSECURITY`) para ler **as suas
próprias vendas**. Ele fica guardado **só no seu computador**, criptografado pelo Windows, e
**nunca** é enviado para ninguém. Passo a passo (em inglês) no **[TUTORIAL.md](TUTORIAL.md)**.

1. Abra o **[roblox.com](https://www.roblox.com)** logado na conta dos seus itens e aperte **F12**.
2. Vá em **Application → Cookies → `https://www.roblox.com`**.
3. Copie o **valor** do cookie **`.ROBLOSECURITY`**.
4. No app, clique em **Conectar conta**, cole o valor e clique em **Conectar**.

> ⚠️ **Nunca compartilhe o seu `.ROBLOSECURITY`.** Ele dá acesso à sua conta. Se desconfiar,
> troque a senha no Roblox (isso invalida o código).

### Baixar

Em **[Releases](https://github.com/marcorpkz/UGC-Tracker/releases)**, escolha o
**`UGC Tracker 45s Setup.exe`** (instalador com atalho e desinstalador) ou a versão portátil
**`UGC Tracker 45s.exe`**. Se o Windows avisar, clique em **Mais informações → Executar assim mesmo**.

> Ferramenta não oficial, sem relação com a Roblox Corporation. As rotas usadas não são
> documentadas e podem mudar.
