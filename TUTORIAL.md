# Tutorial — UGC Tracker 45s

A complete guide to tracking your Roblox UGC item sales in real time.

---

## 1. What it is

The Roblox dashboard only refreshes item sales **once a day**. UGC Tracker reads your own
sales history and shows it **whenever you want**, with charts, item thumbnails, a top-items
ranking and an alert on every new sale.

## 2. Open the app

Download `UGC Tracker 45s.exe` from the [Releases](https://github.com/marcorpkz/UGC-Tracker/releases)
page and open it. No install needed. (Or use the `UGC Tracker 45s Setup.exe` installer, which
adds a Desktop shortcut and an uninstaller.)

If Windows shows "Windows protected your PC", click **More info → Run anyway**. The warning is
because the `.exe` isn't code-signed (common for apps built with PyInstaller); the full source
code is on GitHub.

## 3. Connect your account

The first time, click **Connect account** and enter your account's session code (the
`.ROBLOSECURITY` cookie). That code is what proves you're logged in — it's the only thing that
can read **your** sales.

How to get it:

1. Open **roblox.com** in your browser, logged in to the account that owns the items.
2. Press **F12** (Developer Tools).
3. Go to **Application** → **Cookies** → `https://www.roblox.com`.
4. Copy the **value** of the **`.ROBLOSECURITY`** cookie (the long text).
5. Paste it in the app and click **Connect**.

> 🔒 **Security.** This code grants access to your account. The app stores it **only on your
> computer**, encrypted by Windows protection, and uses it only to read your sales on the Roblox
> site. It is **never** sent to me or to anyone. **Don't paste this code into any other site or
> program** and don't send it to anyone. If in doubt, change your Roblox password — that
> invalidates the code immediately.

## 4. The dashboard

<img src="docs/screenshots/01-overview.jpg" alt="Dashboard overview">

- **Sales** — how many sales in the period.
- **Revenue (Robux)** — what you earned, **net** (already after Roblox's fee).
- **Pending** — Robux from sales that Roblox is still holding (released after a few days). This
  is your real pending balance, the same number shown on Roblox's Revenue summary.
- **Items sold** — how many different items sold.

Under each number, the comparison with the previous period (green = up, red = down).

- **Revenue chart** — a multi-series chart: the total line plus your top items. Hover the points
  for a tooltip with every value, switch the grouping between **Day / Week / Month**, pick a range
  (**7d / 14d / 30d / All**) and **double-click** an item in the legend to see it alone.
- **Top items** — ranked by revenue, each with the item thumbnail, a bar and the sales count.
- **Recent sales** — every sale with the item thumbnail, buyer, time and, when it applies, the
  **pending** mark.

<img src="docs/screenshots/02-chart.jpg" alt="Revenue chart with tooltip">

<img src="docs/screenshots/04-chart-monthly.jpg" alt="Chart grouped by month">

<img src="docs/screenshots/03-table-feed.jpg" alt="Top items and recent sales">

## 5. Periods

The **Today · 7 days · 30 days** buttons change the numbers and the ranking. Switching the
period is instant (it doesn't re-fetch). "Today" counts from midnight, so late at night it
starts almost empty — that's normal.

## 6. Auto-refresh

Under **Settings → Auto-refresh**, the app checks for sales from time to time (default: every
5 minutes). You can also click **Refresh** at any moment. Keep the app open (you can minimize
it) to follow sales live.

## 7. Sale alerts

On every new sale, the app can:

- show an **on-screen toast** (bottom corner);
- play a **sound**;
- send a message to your **Discord webhook**.

For the webhook: create a webhook in your server (Channel settings → Integrations → Webhooks),
paste the link into **Settings → Discord webhook** and click **Test**.

## 8. Account or group

<img src="docs/screenshots/05-settings.jpg" width="620" alt="Settings">

If the items are on **your account**, leave it on **My account** (default). If they're in a
**group**, go to **Settings → Sales source → Group**, enter the **group ID** (the number in the
group link) and use an account with permission to see its finances.

## 9. Export CSV

Under **Recent sales → Export CSV**, you save the fetched period's sales into a spreadsheet
(date, item, Robux, buyer, whether it's pending).

## 10. Which monitor the app opens on

The app opens on the top monitor (when you have more than one) and **remembers where you left
it**: move the window wherever you want and close it; next time it comes back to the same spot.

## 11. Common problems

- **"Invalid or expired code"** — you logged out or changed your password. Get the
  `.ROBLOSECURITY` again (section 3) and connect once more.
- **"This account can't see the group's finances"** — use an account with finance permission in
  the group, or check the group ID in settings.
- **"No connection to Roblox"** — check your internet. If it persists, Roblox may be rate-limiting
  the requests; wait a bit and click Refresh.
- **Old sales don't show up** — the app shows about the last 3 months. For the full history, use
  Roblox's Creator Dashboard.

## 12. Privacy

Everything stays on your computer: the account code (encrypted) and the settings, in
`config.json` next to the `.exe`. The app only talks to the official Roblox site and, if you set
one up, to your Discord webhook. Nothing is sent to anyone else.

---

Made by **45s** · [@desnorte](https://www.roblox.com/users/10941553896/profile)
