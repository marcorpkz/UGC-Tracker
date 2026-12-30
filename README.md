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
your own sales history straight from Roblox and shows everything **whenever you want** — charts,
item thumbnails, a top-items ranking, an earnings calendar, milestones, shareable cards and an
alert on every new sale.

## Features

**Dashboard**
- **Refresh whenever you want** — a refresh button plus auto-refresh every X minutes.
- **Period KPIs** — balance, pending balance, net revenue (Robux), sales and items sold, each
  compared to the previous period, and **clickable** for a detailed breakdown. Switch between
  **Today**, **7 days**, **30 days**, **All** or a **custom date range**.
- **Highlights & metrics** — top-selling and top-grossing item, average price, gross revenue with
  the Roblox fee and your keep %, your best day, and a heads-up on items that stalled (no sales in 30+ days).
- **Revenue chart** — multi-series (total + your top items) with a hover tooltip. Toggle between
  **Robux** and **sales**, group by **Day / Week / Month**, pick **7d / 14d / 30d / All**,
  **scroll to zoom**, **drag to pan**, **click a point to pin & share** it, and double-click a
  legend to isolate one item.
- **Top items** — ranked by revenue, with the thumbnail, sales count and change vs. the previous period.
- **Recent sales** — a live feed with the item thumbnail, buyer, time and whether it's still pending.

**Multiple sources**
- Track your **account and the groups you manage** at the same time. See the combined view or one
  source alone, give each a color, set a default and reorder them. A **split-by-source** bar shows how
  much each one brings in.
- **Robux ⇄ R$** — one click flips every value between Robux and Brazilian Reais (rate is configurable).

**Earnings calendar**
- A month-by-month calendar of what you made each day, with your **best day**, **current streak** and
  **best streak**. Browse past months and, once a month closes, **share it** as a 1080×1080 card.

**Milestones & achievements**
- 42 achievements across revenue, sales, items, buyers, selling days, best day and group members, each
  with a progress bar. Filter by category and **share** a single achievement or a summary card.

**Shareable cards**
- Turn the stats for the selected period and source into a clean 1080×1080 image — **save it as PNG**
  or **copy it** to the clipboard — matching your chosen accent color.

**Alerts & notifications**
- An on-screen toast, a sound and, if you want, a message to your **Discord webhook** on every new sale.
- A **daily summary** when the day turns over (sales, Robux and the day's best item).
- Make it yours: **custom accent color**, **custom notification message** (`{item}` / `{amount}`) and
  your own **notification sound** (`.wav`).

**Interface**
- A clean **dark interface** with a **collapsible sidebar** (Dashboard, Items and Sales pages, plus
  Calendar and Achievements), **click-to-expand KPI cards** and smooth animations throughout. Pick
  from **several themes / accent colors**.

**More**
- **Real pending balance** straight from your Revenue summary — the same number Roblox shows.
- **Export CSV**, **start with Windows**, **English / Português**, and **one-click auto-update**.

## Screenshots

<div align="center">

**Revenue chart** — total plus your top items, with a hover tooltip, Robux/sales toggle, day/week/month grouping, scroll-to-zoom, drag-to-pan and click-to-pin.

<img src="docs/screenshots/02-chart.jpg" width="880" alt="Revenue chart with tooltip">

**Items** — every item ranked by revenue, with type, category, sales and change vs. the previous period.

<img src="docs/screenshots/03-table-feed.jpg" width="880" alt="Items ranked by revenue">

**Recent sales** — a live feed with the buyer, time and pending status, plus CSV export.

<img src="docs/screenshots/08-feed.jpg" width="880" alt="Recent sales feed">

**Earnings calendar** — what you made each day, best day, streaks, and a shareable month card.

<img src="docs/screenshots/05-calendar.jpg" width="820" alt="Earnings calendar">

**Milestones & achievements** — 42 goals with progress, category tabs and sharing.

<img src="docs/screenshots/04-achievements.jpg" width="620" alt="Milestones and achievements">

**Shareable card** — your period stats as a 1080×1080 image to save or copy.

<img src="docs/screenshots/07-share.jpg" width="560" alt="Shareable stats card">

**Settings** — sources, notifications, appearance and general, in tabs.

<img src="docs/screenshots/06-settings.jpg" width="620" alt="Settings">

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
5. In the app, click **Add source**, paste the value and continue.

Then pick what to track with that account — your **personal items** and/or any **groups** whose
finances you can see. Add more sources the same way, and switch or combine them from the source menu
at the top. If a code expires (when you log out or change your password), just add the source again.

> For a group, use an account with permission to see the group's finances.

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
de vendas direto do Roblox e mostra tudo **na hora que você quiser**: gráfico, imagens dos itens,
ranking, calendário de ganhos, conquistas, cartões para compartilhar e aviso a cada venda nova.

### Recursos

- **Atualiza quando você quiser** — botão de atualizar e atualização automática a cada X minutos.
- **Indicadores do período** — saldo, saldo a liberar, receita líquida (Robux), vendas e itens
  vendidos, comparando com o período anterior e **clicáveis** para abrir os detalhes. **Hoje**,
  **7 dias**, **30 dias**, **Tudo** ou **período personalizado**.
- **Destaques e métricas** — item mais vendido e que mais fatura, preço médio, receita bruta com a
  taxa do Roblox e o quanto você fica, melhor dia e aviso de itens parados (30+ dias sem venda).
- **Gráfico de receita** — multi-série (total + itens top), com tooltip, alternância **Robux/Vendas**,
  agrupamento por **Dia / Semana / Mês**, **zoom com o scroll**, **arrastar pra navegar** e **clicar
  num ponto pra fixar e compartilhar**; duplo clique na legenda isola o item.
- **Itens mais vendidos** e **feed de vendas recentes** com imagem, comprador e horário.
- **Várias fontes** — sua conta e os grupos que você gerencia juntos ou separados, cada um com cor,
  divisão por fonte e **Robux ⇄ R$**.
- **Calendário de ganhos** — quanto rendeu por dia, melhor dia, sequências (streaks) e, quando o mês
  fecha, **compartilhar o mês** num cartão.
- **Marcos e conquistas** — 42 conquistas com progresso, abas por categoria e **compartilhar**.
- **Cartão compartilhável** — as stats do período viram uma imagem 1080×1080 pra salvar ou copiar.
- **Avisos a cada venda** (tela, som e **webhook do Discord**), **resumo diário**, **cor de destaque**,
  **mensagem** e **som** de notificação personalizados.
- **Interface escura** com **sidebar recolhível** (páginas Painel, Itens e Vendas + Calendário e
  Conquistas), **cards de KPI clicáveis** e animações suaves; vários **temas / cores de destaque**.
- **Saldo a liberar real**, **Exportar CSV**, **abrir com o Windows**, **PT/EN** e **auto-update**.

### Como conectar

O app usa o código de sessão da **sua** conta (o cookie `.ROBLOSECURITY`) para ler **as suas
próprias vendas**. Ele fica guardado **só no seu computador**, criptografado pelo Windows, e
**nunca** é enviado para ninguém. Passo a passo (em inglês) no **[TUTORIAL.md](TUTORIAL.md)**.

1. Abra o **[roblox.com](https://www.roblox.com)** logado na conta dos seus itens e aperte **F12**.
2. Vá em **Application → Cookies → `https://www.roblox.com`**.
3. Copie o **valor** do cookie **`.ROBLOSECURITY`**.
4. No app, clique em **Adicionar fonte**, cole o valor e continue. Depois escolha o que rastrear
   (sua conta e/ou grupos). Você pode adicionar quantas fontes quiser e alterná-las no menu do topo.

> ⚠️ **Nunca compartilhe o seu `.ROBLOSECURITY`.** Ele dá acesso à sua conta. Se desconfiar,
> troque a senha no Roblox (isso invalida o código).

### Baixar

Em **[Releases](https://github.com/marcorpkz/UGC-Tracker/releases)**, escolha o
**`UGC Tracker 45s Setup.exe`** (instalador com atalho e desinstalador) ou a versão portátil
**`UGC Tracker 45s.exe`**. Se o Windows avisar, clique em **Mais informações → Executar assim mesmo**.

> Ferramenta não oficial, sem relação com a Roblox Corporation. As rotas usadas não são
> documentadas e podem mudar.
