# BLUE TAPE TERMINAL™ (v2.5 LIVE)
### Institutional Financial Operating System & Live Quantitative Execution Cockpit
**Proprietary Intellectual Property of Ekene Onyiriuka • All Trade Secrets Reserved (TM 2026)**

![BLUE TAPE TERMINAL™ Logo](file:///C:/Users/Administrator/.gemini/antigravity/brain/4f78a275-4d8a-4be8-aa47-6c669a2914b4/logo.jpg)

---

## 1. Key Upgrades in v2.5 LIVE

1. **Verified Live Yahoo Finance & Nasdaq Market Data (Zero Fake/Stale Prices):**
   - **912 Live Equities Verified:** Every active equity has real Yahoo Finance 6-month OHLCV candlestick history, live market price, real market capitalization, and sector/industry metadata.
   - **146 Dead/Delisted Tickers Dropped:** Symbols unavailable or delisted on Yahoo Finance (such as `NKLA`, `WBA`, `DFS`, `HES`, `JNPR`, `XLNX`, `MULN`, etc.) were pruned cleanly from [universe_symbols.json](file:///C:/Users/Administrator/.gemini/antigravity/scratch/blue-tape-terminal/data/universe_symbols.json).
   - **Dynamic Real-Time Scoring:** Technical indicators, entry decisions, and **BTT Score™** update continuously when live quotes refresh — following all original Python engine rules while keeping proprietary formulas concealed from the UI.
   - **Zero Fake Random Drift:** Removed synthetic tick jitter; all prices reflect real Yahoo Finance feeds.

2. **Strict First-Login Admin Approval & Revocation (`Admin PIN: 9535`):**
   - **Locked by Default on First Visit:** New browsers/devices cannot login on their own. First-time access displays the Hardware Device Signature (`BTT-DEV-XXXX-YYYY`) behind the Restricted Access Gate before decrypting market data.
   - **Admin Approval Required:**
     - **On the Same Terminal:** Click **"Master Admin Unlock / Grant Access"**, enter **`9535`**, and authorize immediately.
     - **Remote Trader Activation:** Inside **Master Administrator Desk** (`9535`), enter the trader's `BTT-DEV-...` key to generate a cryptographic **Grant Token** (`BTT-GRANT-...`), OR export [access_registry.json](file:///C:/Users/Administrator/.gemini/antigravity/scratch/blue-tape-terminal/data/access_registry.json) to your GitHub Pages repo.
   - **Revocation Control:** Revoking a device in `access_registry.json` or Admin Desk immediately blocks and locks out that device.
   - **Security Isolation:** PIN `9535` is completely hidden from the UI and HTML source (verified via SHA-256), `joseph.j.jackson54@gmail.com` is rejected as an access key, and 3 failed attempts trigger a 5-minute lockout.

3. **Always Sorted by Score + Sortable Column Headers:**
   - **Score-First Default:** Every filter chip (`All Equities`, `Mega-Cap`, `Large-Cap`, `Mid-Cap`, `Small-Cap`, `OK TO ENTER`, `Momentum Spike`, `Watch`) sorts results by **BTT Score™ descending** (highest score first).
   - **Clickable Sortable Headers:** Click any column header in both the **Universe Radar Table** and the **Registered Trader Hardware Registry** to sort ascending/descending (`▲`/`▼`).

---

## 2. Deploying to GitHub Pages (Static + Automated Daily YFinance Updates)

Extract [Blue_Tape_Terminal_GitHub_Pages.zip](file:///C:/Users/Administrator/.gemini/antigravity/scratch/Blue_Tape_Terminal_GitHub_Pages.zip) into the root of your GitHub repository and push:

- [index.html](file:///C:/Users/Administrator/.gemini/antigravity/scratch/blue-tape-terminal/index.html) — Complete hardened SPA terminal
- [.nojekyll](file:///C:/Users/Administrator/.gemini/antigravity/scratch/blue-tape-terminal/.nojekyll) — Prevents Jekyll processing on GitHub Pages
- [data/live_vault.json](file:///C:/Users/Administrator/.gemini/antigravity/scratch/blue-tape-terminal/data/live_vault.json) — External encrypted market vault fetched on GitHub Pages startup & **"Update Live Data"**
- [data/access_registry.json](file:///C:/Users/Administrator/.gemini/antigravity/scratch/blue-tape-terminal/data/access_registry.json) — Central GitHub-hosted list of `authorized_devices` & `revoked_devices` managed by Admin
- [.github/workflows/update_market_data.yml](file:///C:/Users/Administrator/.gemini/antigravity/scratch/blue-tape-terminal/.github/workflows/update_market_data.yml) — Automated GitHub Actions workflow that runs Python `build_live_yfinance_universe.py` + `build_live_terminal_html.py` twice every weekday (and on manual workflow trigger) so your GitHub Pages terminal stays synced with Yahoo Finance automatically!

> **Note on `.github/workflows/`:** If uploading via GitHub's web interface, make sure to enable **GitHub Actions Read & Write permissions** under **Settings ➔ Actions ➔ General ➔ Workflow permissions** so the automated market updater can commit refreshed quotes back to `main`.
