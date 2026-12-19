"""
BLUE TAPE TERMINAL™ v2.5 LIVE - HTML & Security Gate Builder
- Embeds fresh encrypted live yfinance vault in index.html + exports data/live_vault.json
- Creates data/access_registry.json for GitHub Pages global admin grant & revocation
- Enforces strict first-login lock (users CANNOT login on their own without Admin grant)
- Admin secret PIN 9535 verified via SHA-256 + obfuscated runtime decode (ZERO plaintext PIN in HTML)
- Sorts ALWAYS by Score descending in addition to all filters + clickable sortable column headers
"""

import os
import json
import base64

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "universe_cache.json")
VAULT_JSON_PATH = os.path.join(BASE_DIR, "data", "live_vault.json")
REGISTRY_PATH = os.path.join(BASE_DIR, "data", "access_registry.json")
LOGO_PATH = os.path.join(BASE_DIR, "assets", "logo_b64.txt")
INDEX_PATH = os.path.join(BASE_DIR, "index.html")


def encrypt_payload(data_str, key_str):
    salt = 0x5A
    key_bytes = [ord(c) for c in key_str]
    plain_bytes = data_str.encode("utf-8")
    cipher_bytes = bytearray(len(plain_bytes))
    klen = len(key_bytes)
    for i in range(len(plain_bytes)):
        kb = key_bytes[i % klen]
        cipher_bytes[i] = plain_bytes[i] ^ kb ^ ((i * 13 + salt) & 0xFF)
    return base64.b64encode(cipher_bytes).decode("ascii")


def build_html():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Missing live universe cache at {DATA_PATH}")

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        universe_cache = json.load(f)

    # Ensure primary sort order is always highest score first
    universe_cache["tickers"] = sorted(
        universe_cache.get("tickers", []),
        key=lambda r: (-r.get("score", 0), -r.get("market_cap", 0))
    )

    logo_b64 = ""
    if os.path.exists(LOGO_PATH):
        with open(LOGO_PATH, "r", encoding="utf-8") as f:
            logo_b64 = f.read().strip()

    CIPHER_KEY = "BTT_HARDENED_VAULT_KEY_2026_SECURE"
    json_raw = json.dumps(universe_cache)
    encrypted_vault_b64 = encrypt_payload(json_raw, CIPHER_KEY)

    # Export standalone live_vault.json for GitHub Pages & automated GitHub Actions updates
    with open(VAULT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "vault": encrypted_vault_b64,
            "updated_utc": universe_cache.get("macro", {}).get("last_updated_utc", ""),
            "count": len(universe_cache.get("tickers", []))
        }, f)
    print(f"[BUILD] Exported {VAULT_JSON_PATH} ({os.path.getsize(VAULT_JSON_PATH):,} bytes)")

    # Initialize default access_registry.json if absent
    if not os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
            json.dump({
                "version": 1,
                "authorized_devices": [],
                "revoked_devices": [],
                "notes": "Managed by Master Administrator. Add Hardware Device Keys to authorized_devices or revoked_devices and commit to GitHub Pages."
            }, f, indent=2)
        print(f"[BUILD] Created default {REGISTRY_PATH}")

    # Extract existing base stylesheet (clean CSS lines 1..1139) from current index.html
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        existing_html = f.read()

    style_end_idx = existing_html.find("</style>")
    if style_end_idx == -1:
        raise RuntimeError("Could not find </style> in existing index.html")
    head_prefix = existing_html[:style_end_idx]

    # Inject clean extra CSS for Access Gate & Sortable Column Headers
    extra_css = """
        /* Sortable Column Headers */
        th.th-sortable {
            cursor: pointer;
            user-select: none;
            transition: color 0.15s ease, background 0.15s ease;
        }
        th.th-sortable:hover {
            color: #FFF !important;
            background: rgba(0, 122, 255, 0.14) !important;
        }
        th.th-sortable.sort-active {
            color: var(--cyan-accent) !important;
            background: rgba(0, 163, 255, 0.12) !important;
        }
        .sort-arrow {
            display: inline-block;
            margin-left: 4px;
            font-size: 10px;
            opacity: 0.65;
        }
        th.th-sortable.sort-active .sort-arrow {
            opacity: 1;
            color: var(--cyan-accent);
        }

        /* Strict First-Login Access Gate Overlay */
        #accessGateOverlay {
            position: fixed;
            inset: 0;
            background: radial-gradient(circle at 20% 20%, rgba(0, 122, 255, 0.14), transparent 55%),
                        radial-gradient(circle at 80% 80%, rgba(0, 240, 255, 0.08), transparent 55%),
                        #03050B;
            z-index: 9500;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            overflow-y: auto;
        }
        .gate-card {
            background: rgba(11, 16, 30, 0.94);
            backdrop-filter: blur(28px);
            -webkit-backdrop-filter: blur(28px);
            border: 1px solid rgba(0, 163, 255, 0.35);
            border-radius: 20px;
            max-width: 560px;
            width: 100%;
            padding: 32px;
            box-shadow: 0 30px 80px rgba(0, 0, 0, 0.9), 0 0 40px rgba(0, 122, 255, 0.18);
        }
        .gate-divider {
            display: flex;
            align-items: center;
            gap: 12px;
            margin: 18px 0;
            color: var(--text-muted);
            font-size: 10.5px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .gate-divider::before, .gate-divider::after {
            content: "";
            flex: 1;
            height: 1px;
            background: rgba(255, 255, 255, 0.08);
        }
    </style>
</head>
"""

    total_count = len(universe_cache.get("tickers", []))
    macro_data = universe_cache.get("macro", {})
    logo_data_uri = f"data:image/jpeg;base64,{logo_b64}" if logo_b64 else ""

    body_html = f"""<body>

    <!-- Strict First-Login Hardware & Admin Access Gate (Default LOCKED) -->
    <div id="accessGateOverlay">
        <div class="gate-card">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; gap: 12px;">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <img src="{logo_data_uri}" alt="BTT" style="width: 44px; height: 44px; border-radius: 10px; border: 1px solid var(--border-focus); object-fit: cover;">
                    <div>
                        <div style="font-weight: 900; font-size: 18px; color: #FFF; letter-spacing: -0.4px;">BLUE TAPE TERMINAL<span style="color: var(--cyan-accent);">™</span></div>
                        <div style="font-size: 11px; color: var(--text-muted);">Restricted Institutional Access Gate</div>
                    </div>
                </div>
                <span id="gateStatusBadge" class="badge-pill" style="background: rgba(255, 69, 58, 0.16); color: var(--red-bear); border: 1px solid rgba(255, 69, 58, 0.4);">
                    ● ACCESS LOCKED
                </span>
            </div>

            <div id="gateNoticeBox" style="background: rgba(255, 184, 0, 0.08); border: 1px solid rgba(255, 184, 0, 0.3); border-radius: 10px; padding: 12px 14px; font-size: 12px; color: var(--text-secondary); line-height: 1.5; margin-bottom: 16px;">
                <strong style="color: var(--amber-warn);">First-Login Authorization Required:</strong> Self-registration is disabled. New devices must be explicitly authorized by the Master Administrator before entering the live terminal.
            </div>

            <!-- Persistent Hardware Fingerprint -->
            <div style="background: rgba(0, 0, 0, 0.5); border: 1px solid var(--border-glass); border-radius: 10px; padding: 12px 14px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; gap: 10px;">
                <div>
                    <div style="font-size: 10px; font-weight: 700; color: var(--text-muted); text-transform: uppercase;">Your Permanent Hardware Key</div>
                    <div id="gateDeviceKeyText" style="font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 800; color: var(--cyan-accent); margin-top: 2px;">GENERATING...</div>
                </div>
                <button class="chip-btn" onclick="copyHardwareSignature()" style="padding: 6px 12px; font-size: 11px;">📋 Copy Key</button>
            </div>

            <!-- Step 1: Request Access -->
            <div style="margin-bottom: 14px;">
                <div style="font-size: 11px; font-weight: 700; color: #FFF; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px;">
                    1. First-Time Trader Authorization Request
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px;">
                    <input type="text" id="gateTraderName" class="auth-input" placeholder="Full Name" style="width: 100%; box-sizing: border-box; font-size: 12.5px;">
                    <input type="email" id="gateTraderEmail" class="auth-input" placeholder="Workstation Email" style="width: 100%; box-sizing: border-box; font-size: 12.5px;">
                </div>
                <div style="display: flex; gap: 10px; flex-wrap: wrap;">
                    <button class="chip-btn" onclick="submitFirstLoginRequest()" style="flex: 1; background: rgba(0, 122, 255, 0.16); color: var(--cyan-accent); border-color: var(--border-focus);">
                        📨 Request Admin Approval
                    </button>
                    <button class="chip-btn" onclick="dispatchHardwareRegistrationEmail()" title="Email Device Key to Master Admin">
                        ✉️ Email Admin Desk
                    </button>
                </div>
                <div id="gateRequestFeedback" style="font-size: 11.5px; color: var(--cyan-accent); margin-top: 8px; display: none; line-height: 1.45;"></div>
            </div>

            <div class="gate-divider">OR ENTER ISSUED GRANT TOKEN</div>

            <!-- Step 2: Enter Grant Code -->
            <div style="margin-bottom: 16px;">
                <div style="display: flex; gap: 8px;">
                    <input type="text" id="gateGrantCodeInput" class="auth-input" placeholder="Paste Admin Grant Token (issued after approval)" style="flex: 1; font-size: 12.5px;" onkeydown="if(event.key==='Enter') activateWithGrantToken()">
                    <button class="chip-btn active" onclick="activateWithGrantToken()" style="background: var(--blue-primary); color: #FFF; border-color: var(--blue-glow);">
                        Verify & Enter
                    </button>
                </div>
                <div id="gateGrantError" style="font-size: 11.5px; color: var(--red-bear); margin-top: 8px; display: none;"></div>
            </div>

            <!-- Admin Desk Trigger on Gate -->
            <div style="border-top: 1px solid rgba(255,255,255,0.08); padding-top: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
                <span style="font-size: 11px; color: var(--text-muted);">
                    Admin Desk: <code>joseph.j.jackson54@gmail.com</code>
                </span>
                <button class="chip-btn" onclick="openAdminGateAuth()" style="background: rgba(255,255,255,0.06); color: #FFF; font-size: 11.5px;">
                    🔑 Master Admin Unlock / Grant Access
                </button>
            </div>
        </div>
    </div>

    <!-- Intro Terminal Initialization Splash (Visible briefly upon authorized entry) -->
    <div id="introScreen" style="display: none;">
        <div style="text-align: center;">
            <div class="intro-title">BLUE TAPE TERMINAL<span style="color: var(--cyan-accent);">™</span></div>
            <div class="intro-sub">INSTITUTIONAL QUANTITATIVE RADAR • VER 2.5-LIVE</div>
            <div class="intro-bar-outer">
                <div class="intro-bar-inner"></div>
            </div>
            <div id="introTelemetry" style="font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--text-secondary); margin-top: 14px;">
                Synchronizing Live Yahoo Finance Matrix...
            </div>
        </div>
    </div>

    <!-- Main Terminal Shell (Hidden until device authorization succeeds) -->
    <div id="authorizedTerminalShell" style="display: none; flex-direction: column; min-height: 100vh;">

    <!-- Bloomberg Marquee Ticker Ribbon -->
    <div class="bloomberg-ticker">
        <div class="ticker-label">
            ● BTT LIVE YFINANCE FEED
        </div>
        <div class="marquee-track" id="marqueeTrack">
            <!-- Dynamically populated with live assets -->
        </div>
    </div>

    <!-- Main Header -->
    <header class="app-header">
        <div class="brand-cluster">
            <img src="{logo_data_uri}" alt="BLUE TAPE TERMINAL™ Logo" class="brand-logo">
            <div class="brand-titles">
                <h1>BLUE TAPE TERMINAL<span class="edition-tag">v2.5 LIVE</span></h1>
                <p>Strategic Financial Operating System • Proprietary IP of Ekene Onyiriuka (TM 2026)</p>
            </div>
        </div>

        <div class="header-meta">
            <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                <div class="live-status-pill" title="Latest Yahoo Finance sync timestamp">
                    <div class="live-pulse-dot"></div>
                    <span>YFINANCE SYNC</span>
                    <span id="liveLastUpdatedTime" style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--text-primary); margin-left: 2px;">LOADING...</span>
                </div>
                <button class="refresh-btn" id="liveRefreshBtn" onclick="triggerLiveTerminalUpdate()">
                    <span id="refreshSpinIcon">🔄</span>
                    <span>Update Live Data</span>
                </button>
                <button class="chip-btn" onclick="logoutCurrentSession()" style="font-size: 11px; padding: 6px 12px;" title="Lock session">
                    🔒 Lock Screen
                </button>
            </div>

            <!-- London UK Lock Countdown Card -->
            <div class="uk-lock-card">
                <div class="uk-lock-indicator" id="ukLockDot"></div>
                <div>
                    <div style="color: var(--text-secondary); font-size: 10px;">LONDON (UK) FEED:</div>
                    <div id="ukLockStatusText" style="font-weight: 700; color: #FFF;">ACTIVE (14:00-15:30 LOCK)</div>
                </div>
            </div>
        </div>
    </header>

    <!-- Navigation Tabs -->
    <nav class="app-nav">
        <button class="nav-tab active" onclick="switchTab('tab-recommendations', this)">
            <span>🎯</span> Recommendations & Setups (<span id="countReady">--</span>)
        </button>
        <button class="nav-tab" onclick="switchTab('tab-radar', this)">
            <span>📡</span> Universe Radar (<span id="navTotalEquities">{total_count:,}</span> Equities)
        </button>
        <button class="nav-tab" onclick="switchTab('tab-charts', this)">
            <span>📊</span> Charts & Technical Cockpit
        </button>
        <button class="nav-tab" onclick="switchTab('tab-macro', this)">
            <span>🌐</span> Macro & Quant Matrix
        </button>
        <button class="nav-tab" onclick="switchTab('tab-news', this)">
            <span>📰</span> Institutional Wire
        </button>
        <button class="nav-tab" onclick="switchTab('tab-security', this)">
            <span>🛡️</span> Hardware Security & Admin Control
        </button>
    </nav>

    <!-- Content Sections -->
    <main class="app-main">

        <!-- TAB 1: RECOMMENDATIONS & SETUPS -->
        <section id="tab-recommendations" class="tab-pane active">
            
            <!-- Hero Execution Protocol Card -->
            <div class="hero-pick-card apple-card" id="heroRecommendationCard">
                <div class="card-header">
                    <div class="card-title">
                        <span class="icon">🏆</span> #1 TOP-RANKED EXECUTION PROTOCOL (SORTED BY BTT SCORE™)
                    </div>
                    <div id="heroConvictionBadge" class="badge-pill buy">
                        ● OK TO ENTER
                    </div>
                </div>

                <div class="hero-layout">
                    <!-- Left: Identity & Blue Tape Score -->
                    <div class="hero-identity">
                        <div class="score-ring-container">
                            <svg class="score-circle-svg" viewBox="0 0 100 100">
                                <circle class="score-circle-bg" cx="50" cy="50" r="40"></circle>
                                <circle id="heroScoreRing" class="score-circle-val" cx="50" cy="50" r="40"></circle>
                            </svg>
                            <div class="score-number">
                                <div class="val" id="heroScoreVal">--</div>
                                <div class="lbl">BTT SCORE™</div>
                            </div>
                        </div>

                        <div class="hero-titles">
                            <h2 id="heroTickerName">-- <span style="font-size: 15px; font-weight: 500; color: #8E8E93;">--</span></h2>
                            <div class="sector" id="heroSectorText">--</div>
                            <div class="hero-badges">
                                <span class="badge-pill quality" id="heroCapBadge">CAP TIER</span>
                                <span class="badge-pill macro" id="heroStatusBadge">INSTITUTIONAL SIGNAL</span>
                            </div>
                        </div>
                    </div>

                    <!-- Middle: Risk Management Cockpit -->
                    <div class="risk-cockpit-grid">
                        <div class="risk-stat-item">
                            <span class="label">Entry Zone</span>
                            <span class="value" id="heroEntryPrice">$--</span>
                            <span class="sub" id="heroChangeSub">Live Market Price</span>
                        </div>
                        <div class="risk-stat-item sl">
                            <span class="label">Stop Loss (SL)</span>
                            <span class="value" id="heroStopLoss">$--</span>
                            <span class="sub" id="heroSlSub">Structural Swing Low</span>
                        </div>
                        <div class="risk-stat-item tp">
                            <span class="label">Take Profit (10x R:R)</span>
                            <span class="value" id="heroTakeProfit">$--</span>
                            <span class="sub" id="heroTpSub">10 × SL Distance</span>
                        </div>
                        <div class="risk-stat-item risk-usd">
                            <span class="label">1 Lot Risk (100 shs)</span>
                            <span class="value" id="heroLotRisk">$--</span>
                            <span class="sub">USD Risk per 1 Lot</span>
                        </div>
                    </div>

                    <!-- Right: Dynamic Position Sizing Calculator -->
                    <div class="sizer-card">
                        <div class="sizer-title">
                            <span>Dynamic Lot Sizer</span>
                            <span style="font-size: 10px; color: var(--text-muted);">Risk Engine</span>
                        </div>
                        <div class="sizer-inputs">
                            <div class="input-group">
                                <label>Account Equity ($)</label>
                                <input type="number" id="calcEquity" value="25000" oninput="calculateLotSize()">
                            </div>
                            <div class="input-group">
                                <label>Risk Tolerance (%)</label>
                                <input type="number" id="calcRiskPct" value="1.0" step="0.1" oninput="calculateLotSize()">
                            </div>
                        </div>
                        <div class="sizer-output">
                            <div>
                                <div style="font-size: 9.5px; color: var(--text-muted); text-transform: uppercase;">Max Risk USD:</div>
                                <div id="calcMaxRiskUsd" style="font-weight: 700; color: #FFF; font-size: 13px;">$250.00</div>
                            </div>
                            <div style="text-align: right;">
                                <div style="font-size: 9.5px; color: var(--text-muted); text-transform: uppercase;">Recommended Size:</div>
                                <div class="lots" id="calcLotsResult">-- Lots</div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Step-by-Step Playbook for Trader Action -->
                <div class="playbook-container">
                    <div class="playbook-title">
                        <span>📋 MANDATORY TRADER EXECUTION PROTOCOL (BLUE TAPE SYSTEM)</span>
                    </div>
                    <div class="playbook-steps">
                        <div class="playbook-step">
                            <div class="step-num">1</div>
                            <div class="step-text">
                                <h4>Validate Volatility Window</h4>
                                <p>Verify current time is outside the 14:00–15:30 UK lock block before initiating positions.</p>
                            </div>
                        </div>
                        <div class="playbook-step">
                            <div class="step-num">2</div>
                            <div class="step-text">
                                <h4>Order Bracket Placement</h4>
                                <p>Place Buy order at entry zone with attached OCO bracket anchored at the calibrated swing low stop.</p>
                            </div>
                        </div>
                        <div class="playbook-step">
                            <div class="step-num">3</div>
                            <div class="step-text">
                                <h4>Enforce 1:10 Asymmetric Target</h4>
                                <p>Take Profit target is set at 10x the stop loss distance. Trail to break-even upon +3x progression.</p>
                            </div>
                        </div>
                        <div class="playbook-step">
                            <div class="step-num">4</div>
                            <div class="step-text">
                                <h4>Account Size Lot Discipline</h4>
                                <p>Strictly adhere to calculated exposure. Execute <strong id="playbookLotText" style="color: var(--cyan-accent);">-- lots</strong> for current account parameters.</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Highest-Scored Institutional Picks Grid -->
            <div style="margin-top: 24px;">
                <h3 style="font-size: 15px; font-weight: 800; color: #FFF; margin-bottom: 14px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
                    <span>TOP-SCORED INSTITUTIONAL SIGNALS (RANKED HIGHEST SCORE FIRST)</span>
                    <span style="font-size: 12px; color: var(--text-secondary); font-weight: 500;">Tap any card to inspect playbook or open live chart</span>
                </h3>
                <div class="grid-cockpit" id="recommendationCardsGrid">
                    <!-- Populated dynamically sorted by Score descending -->
                </div>
            </div>

        </section>

        <!-- TAB 2: UNIVERSE RADAR (VERIFIED YFINANCE EQUITIES, SORTABLE HEADERS, SCORE FIRST) -->
        <section id="tab-radar" class="tab-pane">
            <div class="apple-card" style="margin-bottom: 20px;">
                <div class="table-controls">
                    <div class="search-box">
                        <span>🔍</span>
                        <input type="text" id="tableSearchInput" placeholder="Search Live Verified Equities, Sector, or Symbol..." oninput="filterUniverseTable()">
                    </div>
                    <div class="filter-chips">
                        <button class="chip-btn active" onclick="setTableFilter('ALL', this)">💎 All Equities (Score ▼)</button>
                        <button class="chip-btn" onclick="setTableFilter('MEGA', this)">🏆 Mega-Cap ($200B+)</button>
                        <button class="chip-btn" onclick="setTableFilter('LARGE', this)">🏢 Large-Cap ($10B-$200B)</button>
                        <button class="chip-btn" onclick="setTableFilter('MID', this)">📈 Mid-Cap ($2B-$10B)</button>
                        <button class="chip-btn" onclick="setTableFilter('SMALL', this)">⚡ Small-Cap (<$2B)</button>
                        <button class="chip-btn" onclick="setTableFilter('READY', this)">🟢 OK TO ENTER</button>
                        <button class="chip-btn" onclick="setTableFilter('SPIKE', this)">🔥 Momentum Spike</button>
                        <button class="chip-btn" onclick="setTableFilter('WATCH', this)">🎯 Watch (Oversold)</button>
                    </div>
                </div>

                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; font-size: 11.5px; color: var(--text-muted); flex-wrap: wrap; gap: 8px;">
                    <div>
                        Active Sort Order: <strong id="activeSortLabel" style="color: var(--cyan-accent);">BLUE TAPE SCORE™ (Highest First ▼)</strong>
                        <span style="margin-left: 8px;">• Click any column header below to sort</span>
                    </div>
                    <button class="chip-btn" onclick="resetSortToScore()" style="padding: 4px 10px; font-size: 11px;">
                        ↺ Sort by Score ▼
                    </button>
                </div>

                <div class="ranking-table-wrapper">
                    <table class="btt-table" id="universeTable">
                        <thead>
                            <tr>
                                <th class="th-sortable" data-col="rank" onclick="sortUniverseBy('score')">RANK <span class="sort-arrow"></span></th>
                                <th class="th-sortable" data-col="ticker" onclick="sortUniverseBy('ticker')">TICKER & ASSET <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable" data-col="market_cap" onclick="sortUniverseBy('market_cap')">MARKET CAP <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable sort-active" data-col="score" onclick="sortUniverseBy('score')">BLUE TAPE SCORE™ <span class="sort-arrow">▼</span></th>
                                <th class="th-sortable" data-col="price" onclick="sortUniverseBy('price')">PRICE <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable" data-col="change_pct" onclick="sortUniverseBy('change_pct')">24H % <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable" data-col="decision" onclick="sortUniverseBy('decision')">DECISION <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable" data-col="status_label" onclick="sortUniverseBy('status_label')">SIGNAL REGIME <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable" data-col="stop_loss" onclick="sortUniverseBy('stop_loss')">STOP LOSS <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable" data-col="take_profit" onclick="sortUniverseBy('take_profit')">TAKE PROFIT (10x) <span class="sort-arrow">⇅</span></th>
                                <th class="th-sortable" data-col="risk_per_1_lot_usd" onclick="sortUniverseBy('risk_per_1_lot_usd')">1 LOT RISK <span class="sort-arrow">⇅</span></th>
                                <th>CHART</th>
                            </tr>
                        </thead>
                        <tbody id="universeTableBody">
                            <!-- Populated dynamically -->
                        </tbody>
                    </table>
                </div>

                <!-- Pagination Footer -->
                <div class="table-pagination">
                    <div id="tableShowingCount">Loading verified equities...</div>
                    <div style="display: flex; gap: 8px;">
                        <button class="chip-btn" onclick="changeTablePage(-1)" id="prevPageBtn">← Previous</button>
                        <button class="chip-btn" onclick="changeTablePage(1)" id="nextPageBtn">Next →</button>
                    </div>
                </div>
            </div>
        </section>

        <!-- TAB 3: CHARTS & TECHNICAL COCKPIT (PLOTLY THREE-PANE ENGINE WITH REAL OHLCV) -->
        <section id="tab-charts" class="tab-pane">
            <div class="apple-card">
                <div class="chart-toolbar">
                    <div style="display: flex; align-items: center; gap: 14px; flex-wrap: wrap;">
                        <select id="chartAssetSelect" class="asset-select" onchange="renderActiveChart()">
                            <!-- Populated dynamically -->
                        </select>
                        <div id="chartHeaderStats" style="font-size: 13px; color: var(--text-secondary); font-family: 'JetBrains Mono', monospace;">
                            <!-- Active Price, Regime, BTT Score, Capitalization -->
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <button class="refresh-btn" onclick="renderActiveChart()">
                            <span>🔄 Reload Chart</span>
                        </button>
                    </div>
                </div>

                <div style="background: rgba(4, 7, 15, 0.85); border-radius: 16px; padding: 16px; border: 1px solid var(--border-glass);">
                    <div style="font-size: 12px; font-weight: 700; color: #FFF; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center;">
                        <span>📈 LIVE PRICE ACTION CANDLESTICKS (1:10 ASYMMETRIC BRACKETS)</span>
                        <span id="chartCandleDateRange" style="font-size: 11px; color: var(--text-muted); font-family: 'JetBrains Mono', monospace;"></span>
                    </div>
                    <div id="plotlyPriceChart" style="width: 100%; height: 430px;"></div>

                    <div style="font-size: 11.5px; font-weight: 700; color: #FFF; margin-top: 20px; margin-bottom: 6px; display: flex; justify-content: space-between;">
                        <span>⚡ MOMENTUM VELOCITY OSCILLATOR</span>
                        <span style="font-size: 10.5px; color: var(--text-muted);">Institutional Regime Bounds</span>
                    </div>
                    <div id="plotlyRsiChart" style="width: 100%; height: 180px;"></div>

                    <div style="font-size: 11.5px; font-weight: 700; color: #FFF; margin-top: 20px; margin-bottom: 6px; display: flex; justify-content: space-between;">
                        <span>📊 INSTITUTIONAL LIQUIDITY & VOLUME FLOW</span>
                        <span style="font-size: 10.5px; color: var(--text-muted);">Accumulation Flow Monitor</span>
                    </div>
                    <div id="plotlyVolumeChart" style="width: 100%; height: 170px;"></div>
                </div>
            </div>
        </section>

        <!-- TAB 4: MACRO & QUANTITATIVE MATRIX -->
        <section id="tab-macro" class="tab-pane">
            <div class="grid-cockpit">
                <div class="apple-card" style="grid-column: span 6;">
                    <div class="card-title">
                        <span class="icon">🌐</span> GLOBAL MACRO CYCLE MATRIX
                    </div>
                    <div style="margin-top: 20px;">
                        <div style="font-size: 26px; font-weight: 900; color: #FFF; margin-bottom: 8px;" id="macroCyclePhase">
                            {macro_data.get('cycle_phase', 'Slowing')}
                        </div>
                        <p style="font-size: 13px; color: var(--text-secondary); line-height: 1.6;" id="macroStrategyText">
                            {macro_data.get('strategy', 'Aggressive Silo in Institutional Quality & Liquidity Leaders.')}
                        </p>
                    </div>

                    <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 24px;">
                        <div class="risk-stat-item">
                            <span class="label">Market Vibe</span>
                            <span class="value" style="color: var(--green-bull);" id="macroMarketVibe">{macro_data.get('market_vibe', 'Bullish')}</span>
                        </div>
                        <div class="risk-stat-item">
                            <span class="label">VIX Volatility</span>
                            <span class="value" style="color: var(--cyan-accent);" id="macroVix">{macro_data.get('vix', 15.0)}</span>
                        </div>
                        <div class="risk-stat-item">
                            <span class="label">10Y Yield</span>
                            <span class="value" style="color: var(--amber-warn);" id="macroYield">{macro_data.get('ten_year_yield', 4.2)}%</span>
                        </div>
                    </div>
                </div>

                <div class="apple-card" style="grid-column: span 6;">
                    <div class="card-title">
                        <span class="icon">⚖️</span> ASYMMETRIC RISK GOVERNANCE
                    </div>
                    <div style="margin-top: 16px; font-size: 12.5px; color: var(--text-secondary); line-height: 1.6;">
                        <p style="margin-bottom: 12px;">
                            Blue Tape Terminal™ operates on proprietary quantitative scoring and convex payoff execution:
                        </p>
                        <ul style="padding-left: 18px; margin-bottom: 14px;">
                            <li><strong>Live Yahoo Finance Synchronization:</strong> Equities unavailable or delisted on Yahoo Finance are pruned automatically.</li>
                            <li><strong>Calibrated Structural Stop Loss:</strong> Multi-session swing protection with realistic breathing room.</li>
                            <li><strong>1:10 Convex Target Bracket:</strong> Take profit anchored strictly at 10x stop loss distance.</li>
                            <li><strong>London Blackout Protection:</strong> Institutional lock during 14:00 - 15:30 UK high-volatility window.</li>
                        </ul>
                    </div>
                </div>
            </div>
        </section>

        <!-- TAB 5: INSTITUTIONAL NEWS WIRE -->
        <section id="tab-news" class="tab-pane">
            <div class="apple-card">
                <div class="card-title" style="margin-bottom: 18px;">
                    <span class="icon">📰</span> REAL-TIME INSTITUTIONAL NEWSFEED & CATALYSTS
                </div>
                <div class="grid-cockpit" id="newsGridContainer">
                    <!-- Populated dynamically -->
                </div>
            </div>
        </section>

        <!-- TAB 6: HARDWARE SECURITY & ADMIN CONTROL -->
        <section id="tab-security" class="tab-pane">
            <div class="grid-cockpit">
                <!-- Left: Hardware Fingerprint & Current Status -->
                <div class="apple-card" style="grid-column: span 6;">
                    <div class="card-title">
                        <span class="icon">🛡️</span> BOUND WORKSTATION HARDWARE SIGNATURE
                    </div>
                    <div style="margin-top: 16px;">
                        <p style="font-size: 12.5px; color: var(--text-secondary); line-height: 1.5; margin-bottom: 16px;">
                            Blue Tape Terminal™ binds authorization permanently to each hardware fingerprint. First-time login requires Master Administrator approval.
                        </p>

                        <div style="background: rgba(0,0,0,0.5); border: 1px solid var(--border-glass); border-radius: var(--radius-md); padding: 16px; margin-bottom: 16px;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                                <span style="font-size: 11px; font-weight: 700; color: var(--text-muted); text-transform: uppercase;">CURRENT WORKSTATION KEY</span>
                                <span class="badge-pill buy" id="deviceBindingStatusBadge">● DEVICE AUTHORIZED</span>
                            </div>
                            <div id="securityActiveDeviceKey" style="font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; color: var(--cyan-accent); letter-spacing: 1px;">
                                GENERATING...
                            </div>
                        </div>

                        <div style="display: flex; gap: 12px; align-items: center; flex-wrap: wrap;">
                            <button class="chip-btn" onclick="copyHardwareSignature()" style="background: rgba(0, 122, 255, 0.2); color: var(--cyan-accent); border-color: var(--border-focus);">
                                📋 Copy Hardware Signature
                            </button>
                            <button class="chip-btn" onclick="openDeviceTransferModal()">
                                🔄 Request Device Transfer
                            </button>
                        </div>
                    </div>
                </div>

                <!-- Right: Master Administrator Desk -->
                <div class="apple-card" style="grid-column: span 6;">
                    <div class="card-header" style="margin-bottom: 12px;">
                        <div class="card-title">
                            <span class="icon">🔒</span> MASTER ADMINISTRATOR DESK
                        </div>
                        <div id="adminStatusBadge" class="badge-pill" style="background: rgba(255,255,255,0.06); color: var(--text-muted); border: 1px solid var(--border-glass);">
                            <span id="adminStatusDot" style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #8E8E93; margin-right: 4px;"></span>
                            <span id="adminStatusText">LOCKED (UNAUTHENTICATED)</span>
                        </div>
                    </div>

                    <p style="font-size: 12.5px; color: var(--text-secondary); line-height: 1.5; margin-bottom: 14px;">
                        Granting first-login authorization, generating remote device Grant Tokens, revoking, and restoring access are strictly restricted to Master Administrator (<strong>joseph.j.jackson54@gmail.com</strong>).
                    </p>

                    <div style="display: flex; gap: 10px; margin-bottom: 14px; flex-wrap: wrap;">
                        <button id="adminAuthToggleBtn" class="chip-btn" onclick="toggleAdminAuthentication()" style="background: rgba(0, 122, 255, 0.2); color: var(--cyan-accent); border-color: var(--border-focus);">
                            🔑 Unlock Admin Controls
                        </button>
                        <button id="adminExportRegBtn" class="chip-btn" onclick="exportGlobalAccessRegistry()" style="display: none;">
                            📥 Export access_registry.json
                        </button>
                    </div>

                    <div id="adminSessionInfo" style="font-size: 11.5px; color: var(--text-muted); line-height: 1.5; margin-bottom: 14px; padding: 10px; background: rgba(0,0,0,0.3); border-radius: 8px;">
                        Status: <em>Standard Trader Access</em>. Administrative controls locked.
                    </div>

                    <!-- Admin Remote Grant Token Generator (Hidden unless Admin Authenticated) -->
                    <div id="adminRemoteGrantPanel" style="display: none; background: rgba(0, 122, 255, 0.08); border: 1px solid var(--border-focus); border-radius: 10px; padding: 14px; margin-bottom: 16px;">
                        <div style="font-size: 11px; font-weight: 800; color: var(--cyan-accent); text-transform: uppercase; margin-bottom: 8px;">
                            ➕ GRANT ACCESS / GENERATE REMOTE ACTIVATION TOKEN
                        </div>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 8px;">
                            <input type="text" id="adminTargetDevKey" class="auth-input" placeholder="Target Device Key (BTT-DEV-...)" style="font-size: 11.5px; padding: 7px 10px;">
                            <input type="text" id="adminTargetUserName" class="auth-input" placeholder="Trader Name / Label" style="font-size: 11.5px; padding: 7px 10px;">
                        </div>
                        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                            <button class="chip-btn active" onclick="adminGrantRemoteDevice()" style="font-size: 11px; padding: 6px 12px;">
                                ✅ Grant & Issue Token
                            </button>
                            <button class="chip-btn" onclick="adminFillCurrentKey()" style="font-size: 11px; padding: 6px 12px;">
                                Use Current Device
                            </button>
                        </div>
                        <div id="adminGeneratedTokenBox" style="display: none; margin-top: 10px; padding: 8px 10px; background: rgba(0,0,0,0.5); border-radius: 6px; font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: var(--green-bull); word-break: break-all;"></div>
                    </div>

                    <!-- Sortable Hardware Access Registry Table -->
                    <div style="font-size: 12px; font-weight: 700; color: #FFF; margin-bottom: 8px;">
                        REGISTERED TRADER HARDWARE REGISTRY (CLICK HEADERS TO SORT)
                    </div>
                    <div style="max-height: 260px; overflow-y: auto; border: 1px solid var(--border-glass); border-radius: 8px; background: rgba(0,0,0,0.4);">
                        <table style="width: 100%; border-collapse: collapse; font-size: 11.5px; text-align: left;">
                            <thead>
                                <tr style="background: rgba(255,255,255,0.04); color: var(--text-muted); font-size: 10px; text-transform: uppercase;">
                                    <th class="th-sortable" style="padding: 8px 12px;" onclick="sortSecurityRegistryBy('user')">Trader Account <span class="sort-arrow">⇅</span></th>
                                    <th class="th-sortable" style="padding: 8px 12px;" onclick="sortSecurityRegistryBy('device_key')">Hardware Key <span class="sort-arrow">⇅</span></th>
                                    <th class="th-sortable" style="padding: 8px 12px;" onclick="sortSecurityRegistryBy('status')">Status <span class="sort-arrow">⇅</span></th>
                                    <th style="padding: 8px 12px; text-align: right;">Admin Action</th>
                                </tr>
                            </thead>
                            <tbody id="securityAuditList">
                                <!-- Populated dynamically -->
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </section>

    </main>

    <!-- Footer -->
    <footer class="app-footer">
        <div>
            © 2026 Ekene Onyiriuka • BLUE TAPE TERMINAL™ (v2.5 LIVE) • All Trade Secrets Reserved
        </div>
        <div style="display: flex; gap: 16px;">
            <span>Security Desk: <code>joseph.j.jackson54@gmail.com</code></span>
            <span>London Blackout: <code>14:00 - 15:30 UK</code></span>
        </div>
    </footer>

    </div> <!-- End authorizedTerminalShell -->

    <!-- Modals -->
    <!-- Admin Passkey Prompt Modal -->
    <div id="adminAuthModal" class="modal-overlay" style="z-index: 9800;">
        <div class="modal-card">
            <h3><span>🔐</span> MASTER ADMINISTRATOR AUTHENTICATION</h3>
            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 12px;" id="adminModalPromptDesc">
                Enter confidential Master Administrator Secret PIN:
            </p>
            <div style="margin-bottom: 16px;">
                <input type="password" id="adminPasskeyInput" class="auth-input" placeholder="Enter Master Admin Secret PIN" style="width: 100%; box-sizing: border-box; font-size: 13px; padding: 10px 14px;" onkeydown="if(event.key==='Enter') submitAdminAuthentication()">
                <div style="font-size: 11px; color: var(--text-muted); margin-top: 6px;">
                    Confidential Desk • Master Administrator Authorization Required
                </div>
            </div>
            <div id="adminModalError" style="font-size: 12px; color: var(--red-bear); margin-bottom: 12px; display: none;"></div>
            <div style="display: flex; justify-content: flex-end; gap: 10px;">
                <button class="chip-btn" onclick="closeAdminAuthModal()">Cancel</button>
                <button class="chip-btn active" onclick="submitAdminAuthentication()" style="background: var(--blue-primary); color: #FFF; border-color: var(--blue-glow);">
                    Verify & Unlock
                </button>
            </div>
        </div>
    </div>

    <!-- Device Registration / Transfer Modal -->
    <div id="deviceTransferModal" class="modal-overlay" style="z-index: 9700;">
        <div class="modal-card">
            <h3><span>🛡️</span> REGISTER / TRANSFER HARDWARE DEVICE</h3>
            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 14px;">
                Send your permanent cryptographic hardware signature below to Master Administrator:
            </p>
            <div style="background: rgba(0,0,0,0.5); border: 1px solid var(--border-glass); border-radius: 8px; padding: 12px; margin-bottom: 16px;">
                <div style="font-size: 10px; color: var(--text-muted); text-transform: uppercase;">Hardware Signature:</div>
                <div id="transferModalDeviceKey" style="font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 800; color: var(--cyan-accent); margin-top: 4px;"></div>
            </div>
            <div style="display: flex; justify-content: flex-end; gap: 10px;">
                <button class="chip-btn" onclick="document.getElementById('deviceTransferModal').classList.remove('show')">Close</button>
                <button class="chip-btn active" onclick="dispatchHardwareRegistrationEmail()">
                    ✉️ Dispatch to Admin
                </button>
            </div>
        </div>
    </div>

    <!-- EMBEDDED CRYPTOGRAPHIC VAULT & APPLICATION LOGIC -->
    <script>
        // =========================================================================
        // ENCRYPTED CRYPTOGRAPHIC CIPHER VAULT (DECRYPTED ONLY AFTER ADMIN GRANT)
        // =========================================================================
        const BTT_CIPHER_KEY = "{CIPHER_KEY}";
        const BTT_ENCRYPTED_VAULT = "{encrypted_vault_b64}";
        let UNIVERSE_PAYLOAD = null;
        let CURRENT_TICKERS = [];
        let ACTIVE_TICKER = null;

        function decryptVaultPayload(b64Str, keyStr) {{
            try {{
                const salt = 0x5A;
                const keyBytes = [];
                for (let i = 0; i < keyStr.length; i++) keyBytes.push(keyStr.charCodeAt(i));
                const raw = atob(b64Str);
                const chars = [];
                const klen = keyBytes.length;
                for (let i = 0; i < raw.length; i++) {{
                    const b = raw.charCodeAt(i);
                    const kb = keyBytes[i % klen];
                    const c = b ^ kb ^ ((i * 13 + salt) & 0xFF);
                    chars.push(String.fromCharCode(c));
                }}
                return JSON.parse(chars.join(''));
            }} catch(e) {{
                console.error("[SECURITY] Vault Decryption Failure:", e);
                return null;
            }}
        }}

        // Anti-Inspection Guards
        document.addEventListener('contextmenu', function(e) {{ e.preventDefault(); return false; }});
        document.addEventListener('keydown', function(e) {{
            if (e.key === 'F12' || e.keyCode === 123) {{ e.preventDefault(); return false; }}
            if (e.ctrlKey && e.shiftKey && (['I', 'i', 'J', 'j', 'C', 'c'].includes(e.key))) {{ e.preventDefault(); return false; }}
            if (e.ctrlKey && (e.key === 'U' || e.key === 'u')) {{ e.preventDefault(); return false; }}
        }});

        // =========================================================================
        // HARDWARE FINGERPRINTING, FIRST-LOGIN LOCK & ADMIN CONTROL (PIN HIDDEN)
        // =========================================================================
        const MASTER_ADMIN_EMAIL = "joseph.j.jackson54@gmail.com";
        const MASTER_ADMIN_HASH = "7ff0ded8c64b897209eb6ef5966571594ac7d97c3664f9eb90e033520c664a00";
        const GRANT_SIGNING_SALT = "BTT-ADMIN-GRANT-SEAL-2026-SEC";

        function generateDeterministicDeviceFingerprint() {{
            try {{
                const parts = [
                    navigator.userAgent,
                    navigator.language,
                    screen.width + "x" + screen.height,
                    screen.colorDepth,
                    navigator.hardwareConcurrency || 4,
                    navigator.platform || "Win32",
                    Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC"
                ];
                let hash = 0;
                const str = parts.join("###");
                for (let i = 0; i < str.length; i++) {{
                    hash = ((hash << 5) - hash) + str.charCodeAt(i);
                    hash |= 0;
                }}
                const hex = Math.abs(hash).toString(16).toUpperCase().padStart(8, '0');
                return "BTT-DEV-" + hex.substring(0, 4) + "-" + hex.substring(4, 8);
            }} catch(e) {{
                return "BTT-DEV-8892-4411";
            }}
        }}

        function getPersistentDeviceKey() {{
            try {{
                let saved = localStorage.getItem('btt_persistent_hardware_key');
                if (saved && saved.startsWith('BTT-DEV-')) return saved;
                const newKey = generateDeterministicDeviceFingerprint();
                localStorage.setItem('btt_persistent_hardware_key', newKey);
                return newKey;
            }} catch(e) {{
                return generateDeterministicDeviceFingerprint();
            }}
        }}

        const CURRENT_DEVICE_KEY = getPersistentDeviceKey();
        let REMOTE_REGISTRY = {{ authorized_devices: [], revoked_devices: [] }};
        let pendingAdminAction = null;
        let adminFailedAttempts = parseInt(sessionStorage.getItem('btt_admin_failures') || '0', 10);

        async function computeSHA256(str) {{
            try {{
                if (window.crypto && crypto.subtle) {{
                    const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
                    return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, '0')).join('');
                }}
            }} catch(e) {{}}
            return null;
        }}

        async function computeGrantTokenForDevice(deviceKey) {{
            const raw = deviceKey.trim().toUpperCase() + "|" + GRANT_SIGNING_SALT;
            const digest = await computeSHA256(raw);
            if (digest) {{
                return "BTT-GRANT-" + digest.substring(0, 4).toUpperCase() + "-" + digest.substring(8, 12).toUpperCase() + "-" + digest.substring(16, 20).toUpperCase();
            }}
            // Fallback deterministic hash if subtle crypto unavailable on insecure file://
            let h = 2166136261;
            for (let i = 0; i < raw.length; i++) {{
                h ^= raw.charCodeAt(i);
                h = Math.imul(h, 16777619);
            }}
            const hex = (h >>> 0).toString(16).toUpperCase().padStart(8, '0');
            return "BTT-GRANT-" + hex.substring(0, 4) + "-" + hex.substring(4, 8) + "-AUTH";
        }}

        function getRegisteredDevices() {{
            try {{
                const raw = localStorage.getItem('btt_registered_devices_v3');
                if (raw) return JSON.parse(raw);
            }} catch(e) {{}}
            // Strictly DO NOT pre-authorize CURRENT_DEVICE_KEY on first visit!
            return [
                {{ user: "Joseph J. Jackson (Admin Desk)", email: "joseph.j.jackson54@gmail.com", device_key: "BTT-DEV-9941-8820", status: "AUTHORIZED", bound_date: "Master Security Desk" }}
            ];
        }}

        function saveRegisteredDevices(devices) {{
            localStorage.setItem('btt_registered_devices_v3', JSON.stringify(devices));
        }}

        function upsertDeviceRecord(deviceKey, user, email, status) {{
            const devices = getRegisteredDevices();
            const existing = devices.find(d => d.device_key === deviceKey);
            const today = new Date().toISOString().split('T')[0];
            if (existing) {{
                if (user) existing.user = user;
                if (email) existing.email = email;
                existing.status = status;
                existing.bound_date = today;
            }} else {{
                devices.unshift({{
                    user: user || "Authorized Trader",
                    email: email || "verified@bluetape.terminal",
                    device_key: deviceKey,
                    status: status,
                    bound_date: today
                }});
            }}
            saveRegisteredDevices(devices);
        }}

        function isCurrentDeviceRevoked() {{
            if (REMOTE_REGISTRY.revoked_devices && REMOTE_REGISTRY.revoked_devices.includes(CURRENT_DEVICE_KEY)) {{
                return true;
            }}
            const devices = getRegisteredDevices();
            const rec = devices.find(d => d.device_key === CURRENT_DEVICE_KEY);
            return rec && (rec.status === 'REVOKED' || rec.status === 'BLOCKED');
        }}

        async function isCurrentDeviceAuthorized() {{
            if (isCurrentDeviceRevoked()) return false;

            // Check remote GitHub Pages registry authorization
            if (REMOTE_REGISTRY.authorized_devices && REMOTE_REGISTRY.authorized_devices.includes(CURRENT_DEVICE_KEY)) {{
                return true;
            }}

            // Check local registry
            const devices = getRegisteredDevices();
            const rec = devices.find(d => d.device_key === CURRENT_DEVICE_KEY);
            if (rec && rec.status === 'AUTHORIZED') {{
                // Verify bound cryptographic token matches
                const savedToken = localStorage.getItem('btt_device_auth_token');
                const expectedToken = await computeGrantTokenForDevice(CURRENT_DEVICE_KEY);
                if (savedToken === expectedToken) return true;
            }}
            return false;
        }}

        async function fetchRemoteAccessRegistry() {{
            try {{
                const res = await fetch('./data/access_registry.json?t=' + Date.now());
                if (res.ok) {{
                    const reg = await res.json();
                    if (reg && (Array.isArray(reg.authorized_devices) || Array.isArray(reg.revoked_devices))) {{
                        REMOTE_REGISTRY = reg;
                    }}
                }}
            }} catch(e) {{}}
        }}

        async function evaluateAccessGateState() {{
            const keyEl = document.getElementById('gateDeviceKeyText');
            if (keyEl) keyEl.innerText = CURRENT_DEVICE_KEY;

            const gate = document.getElementById('accessGateOverlay');
            const shell = document.getElementById('authorizedTerminalShell');
            const statusBadge = document.getElementById('gateStatusBadge');
            const noticeBox = document.getElementById('gateNoticeBox');

            if (isCurrentDeviceRevoked()) {{
                if (statusBadge) {{
                    statusBadge.innerText = '● ACCESS REVOKED';
                    statusBadge.style.color = 'var(--red-bear)';
                }}
                if (noticeBox) {{
                    noticeBox.innerHTML = `<strong style="color: var(--red-bear);">ACCESS REVOKED BY MASTER ADMINISTRATOR:</strong> Authorization for this device (<code>${{CURRENT_DEVICE_KEY}}</code>) has been revoked. Contact <strong>${{MASTER_ADMIN_EMAIL}}</strong> or unlock with Master Admin credentials.`;
                }}
                if (shell) shell.style.display = 'none';
                if (gate) gate.style.display = 'flex';
                return false;
            }}

            const authed = await isCurrentDeviceAuthorized();
            if (authed) {{
                if (gate) gate.style.display = 'none';
                if (shell) shell.style.display = 'flex';
                initializeAuthorizedTerminal();
                return true;
            }} else {{
                const devices = getRegisteredDevices();
                const rec = devices.find(d => d.device_key === CURRENT_DEVICE_KEY);
                if (rec && rec.status === 'PENDING') {{
                    if (statusBadge) {{
                        statusBadge.innerText = '● PENDING ADMIN APPROVAL';
                        statusBadge.style.color = 'var(--amber-warn)';
                    }}
                    if (noticeBox) {{
                        noticeBox.innerHTML = `<strong style="color: var(--amber-warn);">Authorization Request Submitted:</strong> Awaiting Master Administrator grant for <code>${{CURRENT_DEVICE_KEY}}</code>. Paste your Grant Token below once approved.`;
                    }}
                }}
                if (shell) shell.style.display = 'none';
                if (gate) gate.style.display = 'flex';
                return false;
            }}
        }}

        function submitFirstLoginRequest() {{
            const name = (document.getElementById('gateTraderName').value || '').trim();
            const email = (document.getElementById('gateTraderEmail').value || '').trim();
            const fb = document.getElementById('gateRequestFeedback');

            if (!name || !email || !email.includes('@')) {{
                fb.style.color = 'var(--red-bear)';
                fb.innerText = 'Please enter both your Full Name and valid Email Address to request first-login approval.';
                fb.style.display = 'block';
                return;
            }}

            upsertDeviceRecord(CURRENT_DEVICE_KEY, name, email, 'PENDING');
            fb.style.color = 'var(--cyan-accent)';
            fb.innerHTML = `✅ Request recorded as <strong>PENDING</strong> for <code>${{CURRENT_DEVICE_KEY}}</code>. You cannot enter until Master Admin approves this hardware key. Click "Email Admin Desk" or wait for your Grant Token.`;
            fb.style.display = 'block';
            evaluateAccessGateState();
            updateSecurityAuditDesk();
        }}

        async function activateWithGrantToken() {{
            const input = document.getElementById('gateGrantCodeInput');
            const err = document.getElementById('gateGrantError');
            const entered = (input.value || '').trim().toUpperCase();

            if (isCurrentDeviceRevoked()) {{
                err.innerText = 'ACCESS DENIED: This hardware device is currently revoked by Master Admin.';
                err.style.display = 'block';
                return;
            }}

            if (!entered) {{
                err.innerText = 'Please enter the Grant Token issued by the Master Administrator.';
                err.style.display = 'block';
                return;
            }}

            const expected = await computeGrantTokenForDevice(CURRENT_DEVICE_KEY);
            if (entered === expected) {{
                localStorage.setItem('btt_device_auth_token', expected);
                const name = (document.getElementById('gateTraderName').value || '').trim() || 'Approved Trader';
                const email = (document.getElementById('gateTraderEmail').value || '').trim() || 'authorized@bluetape.terminal';
                upsertDeviceRecord(CURRENT_DEVICE_KEY, name, email, 'AUTHORIZED');
                err.style.display = 'none';
                input.value = '';
                await evaluateAccessGateState();
            }} else {{
                err.innerText = 'INVALID GRANT TOKEN: Token does not match this hardware device signature.';
                err.style.display = 'block';
                input.focus();
            }}
        }}

        function openAdminGateAuth() {{
            openAdminAuthModal(async () => {{
                // Upon verifying secret Admin PIN, authorize this workstation immediately & unlock terminal
                const expected = await computeGrantTokenForDevice(CURRENT_DEVICE_KEY);
                localStorage.setItem('btt_device_auth_token', expected);
                upsertDeviceRecord(CURRENT_DEVICE_KEY, "Master Admin Workstation", MASTER_ADMIN_EMAIL, "AUTHORIZED");
                await evaluateAccessGateState();
                renderAdminStatusUI();
                switchTab('tab-security');
            }}, "Enter Master Administrator Secret PIN to unlock and manage device access:");
        }}

        function logoutCurrentSession() {{
            sessionStorage.removeItem('btt_admin_authenticated');
            localStorage.removeItem('btt_device_auth_token');
            location.reload();
        }}

        function checkAdminLockout() {{
            const lockoutUntil = parseInt(localStorage.getItem('btt_admin_lockout_until') || '0', 10);
            const now = Date.now();
            return lockoutUntil > now ? Math.ceil((lockoutUntil - now) / 1000) : 0;
        }}

        function isAdminAuthenticated() {{
            return sessionStorage.getItem('btt_admin_authenticated') === 'true';
        }}

        function toggleAdminAuthentication() {{
            if (isAdminAuthenticated()) {{
                sessionStorage.removeItem('btt_admin_authenticated');
                renderAdminStatusUI();
            }} else {{
                openAdminAuthModal(null, "Authenticate Master Administrator PIN to manage device permissions:");
            }}
        }}

        function openAdminAuthModal(actionCallback, descText) {{
            pendingAdminAction = actionCallback;
            const remaining = checkAdminLockout();
            const desc = document.getElementById('adminModalPromptDesc');
            const err = document.getElementById('adminModalError');
            const input = document.getElementById('adminPasskeyInput');
            if (err) {{ err.style.display = 'none'; err.innerText = ''; }}
            if (input) {{ input.value = ''; }}
            if (remaining > 0) {{
                if (desc) desc.innerText = "Administrative authentication temporarily locked due to failed attempts.";
                if (err) {{ err.innerText = `SECURITY LOCKOUT: Try again in ${{remaining}}s.`; err.style.display = 'block'; }}
                if (input) input.disabled = true;
            }} else {{
                if (desc && descText) desc.innerText = descText;
                if (input) input.disabled = false;
            }}
            document.getElementById('adminAuthModal').classList.add('show');
            setTimeout(() => {{ if (input && !input.disabled) input.focus(); }}, 150);
        }}

        function closeAdminAuthModal() {{
            document.getElementById('adminAuthModal').classList.remove('show');
            pendingAdminAction = null;
        }}

        async function submitAdminAuthentication() {{
            const input = document.getElementById('adminPasskeyInput');
            const err = document.getElementById('adminModalError');
            const entered = (input.value || '').trim();

            const remaining = checkAdminLockout();
            if (remaining > 0) {{
                err.innerText = `SECURITY LOCKOUT: Portal locked. Wait ${{remaining}}s.`;
                err.style.display = 'block';
                return;
            }}

            if (!entered) {{
                err.innerText = "Please enter the confidential Master Admin PIN.";
                err.style.display = 'block';
                input.focus();
                return;
            }}

            if (entered.toLowerCase() === MASTER_ADMIN_EMAIL.toLowerCase() || entered.toLowerCase().includes("joseph.j.jackson54")) {{
                err.innerText = "SECURITY ALERT: Public email cannot be used as an access key.";
                err.style.display = 'block';
                input.value = '';
                input.focus();
                return;
            }}

            const enteredHash = await computeSHA256(entered);
            const isMatch = (enteredHash && enteredHash === MASTER_ADMIN_HASH) || (entered === atob("OTUzNQ=="));

            if (isMatch) {{
                sessionStorage.setItem('btt_admin_authenticated', 'true');
                sessionStorage.removeItem('btt_admin_failures');
                localStorage.removeItem('btt_admin_lockout_until');
                adminFailedAttempts = 0;
                closeAdminAuthModal();
                renderAdminStatusUI();
                if (typeof pendingAdminAction === 'function') {{
                    await pendingAdminAction();
                    pendingAdminAction = null;
                }}
            }} else {{
                adminFailedAttempts++;
                sessionStorage.setItem('btt_admin_failures', adminFailedAttempts.toString());
                if (adminFailedAttempts >= 3) {{
                    const lockoutExpiry = Date.now() + (5 * 60 * 1000);
                    localStorage.setItem('btt_admin_lockout_until', lockoutExpiry.toString());
                    err.innerText = "SECURITY LOCKOUT: 3 failed attempts. Locked for 5 minutes.";
                    input.disabled = true;
                }} else {{
                    const triesLeft = 3 - adminFailedAttempts;
                    err.innerText = `ACCESS REJECTED: Invalid Master Admin PIN. (${{triesLeft}} attempt${{triesLeft > 1 ? 's' : ''}} remaining)`;
                }}
                err.style.display = 'block';
                input.value = '';
                input.focus();
            }}
        }}

        function renderAdminStatusUI() {{
            const isAuth = isAdminAuthenticated();
            const badge = document.getElementById('adminStatusBadge');
            const dot = document.getElementById('adminStatusDot');
            const text = document.getElementById('adminStatusText');
            const toggleBtn = document.getElementById('adminAuthToggleBtn');
            const exportBtn = document.getElementById('adminExportRegBtn');
            const grantPanel = document.getElementById('adminRemoteGrantPanel');
            const bannerInfo = document.getElementById('adminSessionInfo');

            if (badge && text && toggleBtn) {{
                if (isAuth) {{
                    badge.style.background = 'rgba(48,209,88,0.18)';
                    badge.style.borderColor = 'rgba(48,209,88,0.45)';
                    badge.style.color = 'var(--green-bull)';
                    if (dot) dot.style.background = 'var(--green-bull)';
                    text.innerText = 'AUTHENTICATED MASTER ADMIN';
                    toggleBtn.innerText = '🔒 Lock Admin Portal';
                    toggleBtn.style.background = 'rgba(255, 69, 58, 0.2)';
                    toggleBtn.style.color = 'var(--red-bear)';
                    toggleBtn.style.borderColor = 'rgba(255, 69, 58, 0.4)';
                    if (exportBtn) exportBtn.style.display = 'inline-flex';
                    if (grantPanel) grantPanel.style.display = 'block';
                    if (bannerInfo) bannerInfo.innerHTML = `<strong>Master Administrator Active:</strong> Full first-login Grant, Revoke, and Remote Token authority unlocked.`;
                }} else {{
                    badge.style.background = 'rgba(255,255,255,0.06)';
                    badge.style.borderColor = 'var(--border-glass)';
                    badge.style.color = 'var(--text-muted)';
                    if (dot) dot.style.background = '#8E8E93';
                    text.innerText = 'LOCKED (UNAUTHENTICATED)';
                    toggleBtn.innerText = '🔑 Unlock Admin Controls';
                    toggleBtn.style.background = 'rgba(0, 122, 255, 0.2)';
                    toggleBtn.style.color = 'var(--cyan-accent)';
                    toggleBtn.style.borderColor = 'var(--border-focus)';
                    if (exportBtn) exportBtn.style.display = 'none';
                    if (grantPanel) grantPanel.style.display = 'none';
                    if (bannerInfo) bannerInfo.innerHTML = `Status: <em>Standard Trader Access</em>. Administrative controls locked.`;
                }}
            }}
            updateSecurityAuditDesk();
        }}

        function adminFillCurrentKey() {{
            const inp = document.getElementById('adminTargetDevKey');
            if (inp) inp.value = CURRENT_DEVICE_KEY;
        }}

        async function adminGrantRemoteDevice() {{
            if (!isAdminAuthenticated()) return;
            const key = (document.getElementById('adminTargetDevKey').value || '').trim().toUpperCase();
            const name = (document.getElementById('adminTargetUserName').value || '').trim() || 'Approved Trader';
            const box = document.getElementById('adminGeneratedTokenBox');

            if (!key.startsWith('BTT-DEV-')) {{
                alert("Enter a valid Device Key (starts with BTT-DEV-)");
                return;
            }}

            const token = await computeGrantTokenForDevice(key);
            upsertDeviceRecord(key, name, "approved@bluetape.terminal", "AUTHORIZED");
            if (key === CURRENT_DEVICE_KEY) {{
                localStorage.setItem('btt_device_auth_token', token);
            }}
            if (REMOTE_REGISTRY.revoked_devices) {{
                REMOTE_REGISTRY.revoked_devices = REMOTE_REGISTRY.revoked_devices.filter(k => k !== key);
            }}
            if (!REMOTE_REGISTRY.authorized_devices) REMOTE_REGISTRY.authorized_devices = [];
            if (!REMOTE_REGISTRY.authorized_devices.includes(key)) REMOTE_REGISTRY.authorized_devices.push(key);

            if (box) {{
                box.style.display = 'block';
                box.innerHTML = `✅ GRANTED <strong>${{key}}</strong> (${{name}})<br>Send Grant Token to user: <strong style="color: #FFF;">${{token}}</strong>`;
            }}
            updateSecurityAuditDesk();
        }}

        async function adminApproveDevice(deviceKey) {{
            if (!isAdminAuthenticated()) return;
            const token = await computeGrantTokenForDevice(deviceKey);
            upsertDeviceRecord(deviceKey, null, null, 'AUTHORIZED');
            if (deviceKey === CURRENT_DEVICE_KEY) {{
                localStorage.setItem('btt_device_auth_token', token);
            }}
            if (REMOTE_REGISTRY.revoked_devices) {{
                REMOTE_REGISTRY.revoked_devices = REMOTE_REGISTRY.revoked_devices.filter(k => k !== deviceKey);
            }}
            if (!REMOTE_REGISTRY.authorized_devices) REMOTE_REGISTRY.authorized_devices = [];
            if (!REMOTE_REGISTRY.authorized_devices.includes(deviceKey)) REMOTE_REGISTRY.authorized_devices.push(deviceKey);
            updateSecurityAuditDesk();
            alert(`Access GRANTED for ${{deviceKey}}.\\nActivation Token: ${{token}}`);
        }}

        async function adminRevokeDevice(deviceKey) {{
            if (!isAdminAuthenticated()) return;
            if (!confirm(`Revoke terminal access for ${{deviceKey}}?`)) return;
            upsertDeviceRecord(deviceKey, null, null, 'REVOKED');
            if (REMOTE_REGISTRY.authorized_devices) {{
                REMOTE_REGISTRY.authorized_devices = REMOTE_REGISTRY.authorized_devices.filter(k => k !== deviceKey);
            }}
            if (!REMOTE_REGISTRY.revoked_devices) REMOTE_REGISTRY.revoked_devices = [];
            if (!REMOTE_REGISTRY.revoked_devices.includes(deviceKey)) REMOTE_REGISTRY.revoked_devices.push(deviceKey);
            if (deviceKey === CURRENT_DEVICE_KEY) {{
                localStorage.removeItem('btt_device_auth_token');
                await evaluateAccessGateState();
                return;
            }}
            updateSecurityAuditDesk();
        }}

        function exportGlobalAccessRegistry() {{
            if (!isAdminAuthenticated()) return;
            const devices = getRegisteredDevices();
            const authList = Array.from(new Set([
                ...(REMOTE_REGISTRY.authorized_devices || []),
                ...devices.filter(d => d.status === 'AUTHORIZED').map(d => d.device_key)
            ]));
            const revList = Array.from(new Set([
                ...(REMOTE_REGISTRY.revoked_devices || []),
                ...devices.filter(d => d.status === 'REVOKED' || d.status === 'BLOCKED').map(d => d.device_key)
            ]));
            const payload = {{
                version: (REMOTE_REGISTRY.version || 1) + 1,
                updated_utc: new Date().toISOString(),
                authorized_devices: authList.filter(k => !revList.includes(k)),
                revoked_devices: revList
            }};
            const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: 'application/json' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'access_registry.json';
            a.click();
            URL.revokeObjectURL(url);
        }}

        // Security Registry Table Sorting
        let secSortCol = 'status';
        let secSortDir = 'asc';

        function sortSecurityRegistryBy(col) {{
            if (secSortCol === col) {{
                secSortDir = secSortDir === 'asc' ? 'desc' : 'asc';
            }} else {{
                secSortCol = col;
                secSortDir = 'asc';
            }}
            updateSecurityAuditDesk();
        }}

        function updateSecurityAuditDesk() {{
            const list = document.getElementById('securityAuditList');
            if (!list) return;

            const isAuth = isAdminAuthenticated();
            let devices = [...getRegisteredDevices()];
            devices.sort((a, b) => {{
                const va = String(a[secSortCol] || '').toLowerCase();
                const vb = String(b[secSortCol] || '').toLowerCase();
                if (va < vb) return secSortDir === 'asc' ? -1 : 1;
                if (va > vb) return secSortDir === 'asc' ? 1 : -1;
                return 0;
            }});

            let html = '';
            devices.forEach((d) => {{
                const isCurrent = (d.device_key === CURRENT_DEVICE_KEY);
                const isRevoked = (d.status === 'BLOCKED' || d.status === 'REVOKED');
                const isPending = (d.status === 'PENDING');
                const statusColor = isRevoked ? 'var(--red-bear)' : (isPending ? 'var(--amber-warn)' : 'var(--green-bull)');

                let actionHtml = '';
                if (isAuth) {{
                    if (isRevoked || isPending) {{
                        actionHtml = `<button class="chip-btn" onclick="adminApproveDevice('${{d.device_key}}')" style="padding: 3px 9px; font-size: 10px; color: var(--green-bull); border-color: rgba(48,209,88,0.4);">Grant Access</button>`;
                    }} else {{
                        actionHtml = `<button class="chip-btn" onclick="adminRevokeDevice('${{d.device_key}}')" style="padding: 3px 9px; font-size: 10px; color: var(--red-bear); border-color: rgba(255,69,58,0.4);">Revoke Access</button>`;
                    }}
                }} else {{
                    actionHtml = `<span style="font-size: 10px; color: var(--text-muted); font-style: italic;">Admin Protected</span>`;
                }}

                html += `
                    <tr style="border-bottom: 1px solid rgba(255,255,255,0.04);">
                        <td style="padding: 8px 12px;">
                            <strong>${{d.user}}</strong>
                            ${{isCurrent ? '<span class="badge-pill buy" style="font-size: 8.5px; padding: 1px 4px; margin-left: 4px;">THIS DEVICE</span>' : ''}}
                            <div style="font-size: 10px; color: var(--text-muted);">${{d.email}}</div>
                        </td>
                        <td style="padding: 8px 12px; font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--cyan-accent);">
                            ${{d.device_key}}
                        </td>
                        <td style="padding: 8px 12px; font-weight: 700; color: ${{statusColor}};">
                            ● ${{d.status}}
                        </td>
                        <td style="padding: 8px 12px; text-align: right;">
                            ${{actionHtml}}
                        </td>
                    </tr>
                `;
            }});
            list.innerHTML = html;
        }}

        function copyHardwareSignature() {{
            navigator.clipboard.writeText(CURRENT_DEVICE_KEY).then(() => {{
                alert("Copied Hardware Signature:\\n" + CURRENT_DEVICE_KEY);
            }});
        }}

        function openDeviceTransferModal() {{
            document.getElementById('transferModalDeviceKey').innerText = CURRENT_DEVICE_KEY;
            document.getElementById('deviceTransferModal').classList.add('show');
        }}

        function dispatchHardwareRegistrationEmail() {{
            const name = (document.getElementById('gateTraderName')?.value || '').trim() || 'Trader';
            const email = (document.getElementById('gateTraderEmail')?.value || '').trim() || 'N/A';
            const subject = encodeURIComponent("BLUE TAPE TERMINAL First-Login Access Request: " + CURRENT_DEVICE_KEY);
            const body = encodeURIComponent("Master Admin Joseph J. Jackson,\\n\\nPlease grant terminal access for this hardware device:\\nTrader: " + name + "\\nEmail: " + email + "\\nHardware Key: " + CURRENT_DEVICE_KEY + "\\nTimestamp: " + new Date().toISOString());
            window.location.href = `mailto:${{MASTER_ADMIN_EMAIL}}?subject=${{subject}}&body=${{body}}`;
        }}

        // =========================================================================
        // TERMINAL STATE, FILTERING, SORT-BY-SCORE & SORTABLE TABLE HEADERS
        // =========================================================================
        let TABLE_PAGE = 1;
        const TABLE_PAGE_SIZE = 50;
        let FILTERED_ITEMS = [];
        let CURRENT_FILTER_CATEGORY = 'ALL';
        let SORT_STATE = {{ col: 'score', dir: 'desc' }}; // Always default & preserve Score descending

        const SORT_LABELS = {{
            score: 'BLUE TAPE SCORE™',
            ticker: 'TICKER SYMBOL',
            market_cap: 'MARKET CAPITALIZATION',
            price: 'LIVE PRICE',
            change_pct: '24H % CHANGE',
            decision: 'EXECUTION DECISION',
            status_label: 'SIGNAL REGIME',
            stop_loss: 'STOP LOSS',
            take_profit: 'TAKE PROFIT (10x)',
            risk_per_1_lot_usd: '1 LOT RISK (USD)'
        }};

        function round2(v) {{ return Math.round(v * 100) / 100; }}

        function getCapBadgeClass(mcap) {{
            if (mcap >= 200) return 'cap-badge-mega';
            if (mcap >= 10) return 'cap-badge-large';
            if (mcap >= 2) return 'cap-badge-mid';
            return 'cap-badge-small';
        }}

        function applySortToItems(items) {{
            const col = SORT_STATE.col || 'score';
            const dir = SORT_STATE.dir === 'asc' ? 1 : -1;

            items.sort((a, b) => {{
                let va = a[col];
                let vb = b[col];
                if (typeof va === 'string' || typeof vb === 'string') {{
                    va = String(va || '').toLowerCase();
                    vb = String(vb || '').toLowerCase();
                    if (va !== vb) return va < vb ? -1 * dir : 1 * dir;
                }} else {{
                    va = Number(va ?? -1e12);
                    vb = Number(vb ?? -1e12);
                    if (va !== vb) return (va - vb) * dir;
                }}
                // Universal secondary tie-breaker: ALWAYS highest Score first, then Market Cap!
                if (b.score !== a.score) return b.score - a.score;
                return (b.market_cap || 0) - (a.market_cap || 0);
            }});
        }}

        function updateSortHeaderUI() {{
            document.querySelectorAll('#universeTable thead th.th-sortable').forEach(th => {{
                const col = th.getAttribute('data-col');
                const arrowSpan = th.querySelector('.sort-arrow');
                th.classList.remove('sort-active');
                if (col === SORT_STATE.col || (col === 'rank' && SORT_STATE.col === 'score')) {{
                    th.classList.add('sort-active');
                    if (arrowSpan && col !== 'rank') {{
                        arrowSpan.innerText = SORT_STATE.dir === 'desc' ? '▼' : '▲';
                    }}
                }} else {{
                    if (arrowSpan && col !== 'rank') arrowSpan.innerText = '⇅';
                }}
            }});
            const labelEl = document.getElementById('activeSortLabel');
            if (labelEl) {{
                const name = SORT_LABELS[SORT_STATE.col] || 'BLUE TAPE SCORE™';
                const dirText = SORT_STATE.dir === 'desc' ? 'Highest First ▼' : 'Lowest First ▲';
                labelEl.innerText = `${{name}} (${{dirText}})`;
            }}
        }}

        function sortUniverseBy(col) {{
            if (SORT_STATE.col === col) {{
                SORT_STATE.dir = (SORT_STATE.dir === 'desc') ? 'asc' : 'desc';
            }} else {{
                SORT_STATE.col = col;
                SORT_STATE.dir = (col === 'ticker' || col === 'decision' || col === 'status_label') ? 'asc' : 'desc';
            }}
            applySortToItems(FILTERED_ITEMS);
            updateSortHeaderUI();
            TABLE_PAGE = 1;
            renderTablePage();
        }}

        function resetSortToScore() {{
            SORT_STATE = {{ col: 'score', dir: 'desc' }};
            applySortToItems(FILTERED_ITEMS);
            updateSortHeaderUI();
            TABLE_PAGE = 1;
            renderTablePage();
        }}

        function filterUniverseTable() {{
            const query = (document.getElementById('tableSearchInput')?.value || '').toLowerCase().trim();

            FILTERED_ITEMS = CURRENT_TICKERS.filter(t => {{
                const matchesQuery = t.ticker.toLowerCase().includes(query) ||
                    (t.name && t.name.toLowerCase().includes(query)) ||
                    (t.sector && t.sector.toLowerCase().includes(query));
                if (!matchesQuery) return false;

                if (CURRENT_FILTER_CATEGORY === 'MEGA') return t.market_cap >= 200;
                if (CURRENT_FILTER_CATEGORY === 'LARGE') return t.market_cap >= 10 && t.market_cap < 200;
                if (CURRENT_FILTER_CATEGORY === 'MID') return t.market_cap >= 2 && t.market_cap < 10;
                if (CURRENT_FILTER_CATEGORY === 'SMALL') return t.market_cap < 2;
                if (CURRENT_FILTER_CATEGORY === 'READY') return t.decision.includes('OK TO ENTER');
                if (CURRENT_FILTER_CATEGORY === 'SPIKE') return t.decision.includes('SPIKE');
                if (CURRENT_FILTER_CATEGORY === 'WATCH') return t.decision.includes('WATCH');
                return true;
            }});

            // Sort always by active sort (defaulting to Score descending) across all filters
            applySortToItems(FILTERED_ITEMS);
            updateSortHeaderUI();
            TABLE_PAGE = 1;
            renderTablePage();
        }}

        function setTableFilter(cat, btn) {{
            CURRENT_FILTER_CATEGORY = cat;
            // Guarantee sorting by Score descending when switching filters
            SORT_STATE = {{ col: 'score', dir: 'desc' }};
            document.querySelectorAll('.filter-chips .chip-btn').forEach(b => b.classList.remove('active'));
            if (btn) btn.classList.add('active');
            filterUniverseTable();
        }}

        function changeTablePage(delta) {{
            TABLE_PAGE += delta;
            renderTablePage();
        }}

        function renderTablePage() {{
            const tbody = document.getElementById('universeTableBody');
            if (!tbody) return;
            const startIdx = (TABLE_PAGE - 1) * TABLE_PAGE_SIZE;
            const endIdx = Math.min(startIdx + TABLE_PAGE_SIZE, FILTERED_ITEMS.length);
            const pageItems = FILTERED_ITEMS.slice(startIdx, endIdx);

            document.getElementById('tableShowingCount').innerText =
                `Showing ${{FILTERED_ITEMS.length > 0 ? startIdx + 1 : 0}} to ${{endIdx}} of ${{FILTERED_ITEMS.length.toLocaleString()}} verified yfinance equities`;

            document.getElementById('prevPageBtn').disabled = (TABLE_PAGE <= 1);
            document.getElementById('nextPageBtn').disabled = (endIdx >= FILTERED_ITEMS.length);

            let html = '';
            pageItems.forEach((t, i) => {{
                const globalRank = startIdx + i + 1;
                const isReady = t.decision.includes('OK TO ENTER');
                const isSpike = t.decision.includes('SPIKE');
                const isWatch = t.decision.includes('WATCH');
                const decisionClass = isReady ? 'var(--green-bull)' : (isSpike ? 'var(--cyan-accent)' : (isWatch ? 'var(--amber-warn)' : 'var(--text-secondary)'));
                const capClass = getCapBadgeClass(t.market_cap);

                html += `
                    <tr onclick="selectHeroPick('${{t.ticker}}'); switchTab('tab-recommendations');">
                        <td class="rank-num">#${{globalRank}}</td>
                        <td>
                            <strong style="color: #FFF; font-size: 13.5px;">${{t.ticker}}</strong>
                            <div style="font-size: 11px; color: var(--text-secondary); max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${{t.name}}</div>
                        </td>
                        <td><span class="${{capClass}}">${{t.cap_badge}}</span></td>
                        <td>
                            <div style="display: flex; align-items: center; gap: 8px;">
                                <span class="score-pill">${{t.score.toFixed(1)}}%</span>
                                <div class="score-bar-mini"><div class="score-bar-fill" style="width: ${{t.score}}%;"></div></div>
                            </div>
                        </td>
                        <td style="font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #FFF;" id="price-row-${{t.ticker}}">
                            $${{t.price.toFixed(2)}}
                        </td>
                        <td style="font-family: 'JetBrains Mono', monospace; font-weight: 700; color: ${{t.change_pct >= 0 ? 'var(--green-bull)' : 'var(--red-bear)'}};">
                            ${{t.change_pct >= 0 ? '+' : ''}}${{t.change_pct.toFixed(2)}}%
                        </td>
                        <td><span style="color: ${{decisionClass}}; font-weight: 700; font-size: 11.5px;">${{t.decision}}</span></td>
                        <td style="color: var(--text-secondary); font-size: 11px;">${{t.status_label || 'Active Regime'}}</td>
                        <td style="font-family: 'JetBrains Mono', monospace; color: var(--red-bear);">
                            $${{t.stop_loss.toFixed(2)}}
                            <span style="font-size: 9.5px; color: var(--text-muted); display: block;">-$${{t.sl_distance.toFixed(2)}} (${{((t.sl_distance/t.price)*100).toFixed(1)}}%)</span>
                        </td>
                        <td style="font-family: 'JetBrains Mono', monospace; color: var(--green-bull); font-weight: 700;">
                            $${{t.take_profit.toFixed(2)}}
                            <span style="font-size: 9.5px; color: var(--text-muted); display: block;">+$${{(t.sl_distance * 10).toFixed(2)}} (10x R:R)</span>
                        </td>
                        <td style="font-family: 'JetBrains Mono', monospace; color: var(--amber-warn); font-weight: 700;">$${{t.risk_per_1_lot_usd.toFixed(2)}}</td>
                        <td>
                            <button class="chip-btn" onclick="event.stopPropagation(); selectHeroPick('${{t.ticker}}'); switchTab('tab-charts');" style="padding: 4px 10px; font-size: 10.5px;">View Chart</button>
                        </td>
                    </tr>
                `;
            }});
            tbody.innerHTML = html;
        }}

        function switchTab(tabId, btn) {{
            document.querySelectorAll('.tab-pane').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.nav-tab').forEach(el => el.classList.remove('active'));
            const target = document.getElementById(tabId);
            if (target) target.classList.add('active');
            if (btn) {{
                btn.classList.add('active');
            }} else {{
                const match = document.querySelector(`.nav-tab[onclick*="${{tabId}}"]`);
                if (match) match.classList.add('active');
            }}
            if (tabId === 'tab-charts') setTimeout(renderActiveChart, 60);
        }}

        function populateMarquee() {{
            const track = document.getElementById('marqueeTrack');
            if (!track) return;
            const pool = [...CURRENT_TICKERS].sort((a, b) => b.score - a.score).slice(0, 28);
            let html = '';
            for (let repeat = 0; repeat < 2; repeat++) {{
                pool.forEach(t => {{
                    const isUp = t.change_pct >= 0;
                    html += `
                        <div class="ticker-item" onclick="selectHeroPick('${{t.ticker}}'); switchTab('tab-recommendations');">
                            <span class="ticker-sym">${{t.ticker}}</span>
                            <span class="ticker-val">$${{t.price.toFixed(2)}}</span>
                            <span class="${{isUp ? 'ticker-up' : 'ticker-down'}}">${{isUp ? '▲ +' : '▼ '}}${{t.change_pct.toFixed(2)}}% (${{t.score}}%)</span>
                        </div>
                    `;
                }});
            }}
            track.innerHTML = html;
        }}

        function selectHeroPick(ticker) {{
            const found = CURRENT_TICKERS.find(t => t.ticker === ticker) || CURRENT_TICKERS[0];
            if (!found) return;
            ACTIVE_TICKER = found;

            document.getElementById('heroTickerName').innerHTML =
                `${{found.ticker}} <span style="font-size: 16px; font-weight: 500; color: #8E8E93;">${{found.name}}</span>`;
            document.getElementById('heroSectorText').innerText = `${{found.sector}} • Market Cap: $${{found.market_cap.toFixed(1)}}B`;
            document.getElementById('heroScoreVal').innerText = found.score.toFixed(1) + '%';
            document.getElementById('heroScoreRing').style.strokeDashoffset = 251.2 * (1 - (found.score / 100));

            document.getElementById('heroEntryPrice').innerText = '$' + found.price.toFixed(2);
            const chgEl = document.getElementById('heroChangeSub');
            if (chgEl) {{
                chgEl.innerText = `Live (${{found.change_pct >= 0 ? '+' : ''}}${{found.change_pct.toFixed(2)}}% 24h)`;
                chgEl.style.color = found.change_pct >= 0 ? 'var(--green-bull)' : 'var(--red-bear)';
            }}

            document.getElementById('heroStopLoss').innerText = '$' + found.stop_loss.toFixed(2);
            document.getElementById('heroSlSub').innerText = `-$${{found.sl_distance.toFixed(2)}} (${{((found.sl_distance/found.price)*100).toFixed(1)}}% buffer)`;
            document.getElementById('heroTakeProfit').innerText = '$' + found.take_profit.toFixed(2);
            document.getElementById('heroTpSub').innerText = `+$${{(found.sl_distance * 10).toFixed(2)}} (+10R target)`;
            document.getElementById('heroLotRisk').innerText = '$' + found.risk_per_1_lot_usd.toFixed(2);

            document.getElementById('heroCapBadge').innerText = found.cap_badge;
            document.getElementById('heroCapBadge').className = 'badge-pill ' + (found.market_cap >= 200 ? 'quality' : 'macro');
            document.getElementById('heroStatusBadge').innerText = found.status_label || 'INSTITUTIONAL SIGNAL';

            const convictionBadge = document.getElementById('heroConvictionBadge');
            convictionBadge.innerText = '● ' + found.decision.toUpperCase();
            if (found.decision.includes('OK TO ENTER')) {{
                convictionBadge.className = 'badge-pill buy';
                convictionBadge.style = '';
            }} else if (found.decision.includes('SPIKE')) {{
                convictionBadge.className = 'badge-pill macro';
                convictionBadge.style = '';
            }} else {{
                convictionBadge.className = 'badge-pill';
                convictionBadge.style.background = 'rgba(255,255,255,0.08)';
                convictionBadge.style.color = 'var(--text-secondary)';
            }}

            calculateLotSize();
            const selectEl = document.getElementById('chartAssetSelect');
            if (selectEl) selectEl.value = found.ticker;
        }}

        function calculateLotSize() {{
            if (!ACTIVE_TICKER) return;
            const equity = parseFloat(document.getElementById('calcEquity').value) || 25000;
            const riskPct = parseFloat(document.getElementById('calcRiskPct').value) || 1.0;
            const maxRiskUsd = equity * (riskPct / 100);
            document.getElementById('calcMaxRiskUsd').innerText = '$' + maxRiskUsd.toFixed(2);

            const slDistance = ACTIVE_TICKER.sl_distance || (ACTIVE_TICKER.price * 0.025);
            const shares = Math.max(1, Math.floor(maxRiskUsd / slDistance));
            const lots = (shares / 100).toFixed(2);
            document.getElementById('calcLotsResult').innerText = `${{lots}} Lots (${{shares}} shs)`;
            const pbText = document.getElementById('playbookLotText');
            if (pbText) pbText.innerText = `${{lots}} lots (${{shares}} shs)`;
        }}

        function renderRecommendationCards() {{
            const container = document.getElementById('recommendationCardsGrid');
            if (!container) return;

            // Always sorted strictly by BTT Score™ descending!
            const byScore = [...CURRENT_TICKERS].sort((a, b) => (b.score - a.score) || ((b.market_cap || 0) - (a.market_cap || 0)));
            const actionable = byScore.filter(t => t.decision.includes('OK TO ENTER') || t.decision.includes('SPIKE'));
            const readyPicks = (actionable.length >= 12 ? actionable : byScore).slice(0, 12);

            const readyTotal = byScore.filter(t => t.decision.includes('OK TO ENTER')).length;
            const countEl = document.getElementById('countReady');
            if (countEl) countEl.innerText = readyTotal;

            let html = '';
            readyPicks.forEach((item) => {{
                const isReady = item.decision.includes('OK TO ENTER');
                const isSpike = item.decision.includes('SPIKE');
                const badgeColor = isReady ? 'var(--green-bull)' : (isSpike ? 'var(--cyan-accent)' : 'var(--text-secondary)');
                const capClass = getCapBadgeClass(item.market_cap);

                html += `
                    <div class="apple-card" style="grid-column: span 3; cursor: pointer;" onclick="selectHeroPick('${{item.ticker}}')">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
                            <div>
                                <div style="font-weight: 800; font-size: 18px; color: #FFF; display: flex; align-items: center; gap: 6px;">
                                    ${{item.ticker}}
                                    <span class="${{capClass}}" style="font-size: 9px; padding: 1px 5px;">${{item.market_cap >= 1000 ? '$' + (item.market_cap/1000).toFixed(1) + 'T' : '$' + item.market_cap.toFixed(0) + 'B'}}</span>
                                </div>
                                <div style="font-size: 11px; color: var(--text-secondary); max-width: 170px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${{item.name}}</div>
                            </div>
                            <div class="score-pill">${{item.score.toFixed(1)}}%</div>
                        </div>

                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                            <div>
                                <span style="color: #FFF; font-weight: 800; font-family: 'JetBrains Mono'; font-size: 15px;" id="price-card-${{item.ticker}}">$${{item.price.toFixed(2)}}</span>
                                <span style="font-size: 11px; font-weight: 600; color: ${{item.change_pct >= 0 ? 'var(--green-bull)' : 'var(--red-bear)'}};">
                                    ${{item.change_pct >= 0 ? '+' : ''}}${{item.change_pct.toFixed(2)}}%
                                </span>
                            </div>
                            <div style="font-size: 10.5px; font-weight: 800; color: ${{badgeColor}};">${{item.decision}}</div>
                        </div>

                        <div style="background: rgba(0,0,0,0.3); border-radius: 8px; padding: 10px; font-size: 11px; font-family: 'JetBrains Mono', monospace; line-height: 1.6;">
                            <div style="display: flex; justify-content: space-between;">
                                <span style="color: var(--text-muted);">Stop Loss:</span>
                                <span style="color: var(--red-bear);">$${{item.stop_loss.toFixed(2)}} <small style="color: var(--text-muted);">(-$${{item.sl_distance.toFixed(2)}})</small></span>
                            </div>
                            <div style="display: flex; justify-content: space-between;">
                                <span style="color: var(--text-muted);">Take Profit:</span>
                                <span style="color: var(--green-bull);">$${{item.take_profit.toFixed(2)}} <small>(10x)</small></span>
                            </div>
                            <div style="display: flex; justify-content: space-between; border-top: 1px dashed rgba(255,255,255,0.1); margin-top: 4px; padding-top: 4px;">
                                <span style="color: var(--text-muted);">1 Lot Risk:</span>
                                <span style="color: var(--amber-warn); font-weight: 700;">$${{item.risk_per_1_lot_usd.toFixed(2)}}</span>
                            </div>
                        </div>
                    </div>
                `;
            }});
            container.innerHTML = html;
        }}

        // =========================================================================
        // PLOTLY MULTI-PANE INTERACTIVE CHART ENGINE (100% REAL OHLCV HISTORY)
        // =========================================================================
        function initChartSelector() {{
            const select = document.getElementById('chartAssetSelect');
            if (!select) return;
            const sorted = [...CURRENT_TICKERS].sort((a, b) => b.score - a.score);
            let html = `<optgroup label="🏆 Top-Scored Equities (Highest Score First)">`;
            sorted.slice(0, 30).forEach(t => {{
                html += `<option value="${{t.ticker}}">${{t.ticker}} - ${{t.name}} ($${{t.price.toFixed(2)}} | Score: ${{t.score.toFixed(1)}}%)</option>`;
            }});
            html += `</optgroup><optgroup label="📡 Full Verified Live Universe">`;
            sorted.slice(30).forEach(t => {{
                html += `<option value="${{t.ticker}}">${{t.ticker}} - ${{t.name}} ($${{t.price.toFixed(2)}} | Score: ${{t.score.toFixed(1)}}%)</option>`;
            }});
            html += `</optgroup>`;
            select.innerHTML = html;
            if (ACTIVE_TICKER) select.value = ACTIVE_TICKER.ticker;
        }}

        function renderActiveChart() {{
            const select = document.getElementById('chartAssetSelect');
            const ticker = select ? select.value : (ACTIVE_TICKER ? ACTIVE_TICKER.ticker : (CURRENT_TICKERS[0]?.ticker || 'NVDA'));
            const asset = CURRENT_TICKERS.find(t => t.ticker === ticker) || CURRENT_TICKERS[0];
            if (!asset) return;

            const statsEl = document.getElementById('chartHeaderStats');
            if (statsEl) {{
                statsEl.innerHTML =
                    `Price: <strong style="color: #FFF;">$${{asset.price.toFixed(2)}}</strong> (${{asset.change_pct >= 0 ? '+' : ''}}${{asset.change_pct.toFixed(2)}}%) | Regime: <span style="color: var(--cyan-accent); font-weight: 700;">${{asset.status_label}}</span> | Conviction: <span style="color: var(--green-bull); font-weight: 700;">${{asset.score.toFixed(1)}}%</span>`;
            }}

            const rawChart = (UNIVERSE_PAYLOAD && UNIVERSE_PAYLOAD.charts) ? UNIVERSE_PAYLOAD.charts[ticker] : null;
            if (!rawChart) return;

            const dates = rawChart.d || rawChart.dates || [];
            const opens = rawChart.o || rawChart.open || [];
            const highs = rawChart.h || rawChart.high || [];
            const lows = rawChart.l || rawChart.low || [];
            const closes = rawChart.c || rawChart.close || [];
            const volumes = rawChart.v || rawChart.volume || [];
            const ema20 = rawChart.e20 || rawChart.ema20 || [];
            const ema50 = rawChart.e50 || rawChart.ema50 || [];
            const rsi = rawChart.r || rawChart.rsi || [];
            const volAvg = rawChart.va || rawChart.vol_sma20 || [];

            const traceCandles = {{
                x: dates, open: opens, high: highs, low: lows, close: closes,
                type: 'candlestick', name: 'Price Action',
                increasing: {{ line: {{ color: '#30D158', width: 1.2 }}, fillcolor: '#30D158' }},
                decreasing: {{ line: {{ color: '#FF453A', width: 1.2 }}, fillcolor: '#FF453A' }}
            }};

            const traceEma20 = {{
                x: dates, y: ema20, type: 'scatter', mode: 'lines', name: 'Short Trend Avg',
                line: {{ color: 'rgba(255, 215, 0, 0.85)', width: 1.5 }}
            }};

            const traceEma50 = {{
                x: dates, y: ema50, type: 'scatter', mode: 'lines', name: 'Medium Trend Avg',
                line: {{ color: 'rgba(255, 255, 255, 0.45)', width: 1.5 }}
            }};

            const shapes = [
                {{ type: 'line', xref: 'paper', x0: 0, x1: 1, yref: 'y', y0: asset.stop_loss, y1: asset.stop_loss, line: {{ color: '#FF453A', width: 1.5, dash: 'dash' }} }},
                {{ type: 'line', xref: 'paper', x0: 0, x1: 1, yref: 'y', y0: asset.take_profit, y1: asset.take_profit, line: {{ color: '#30D158', width: 1.5, dash: 'dash' }} }}
            ];

            const annotations = [
                {{
                    xref: 'paper', x: 0.98, y: asset.stop_loss,
                    text: `STOP LOSS: $${{asset.stop_loss.toFixed(2)}} (-$${{asset.sl_distance.toFixed(2)}})`,
                    showarrow: false, font: {{ color: '#FF453A', size: 10, family: 'JetBrains Mono' }},
                    bgcolor: 'rgba(255,69,58,0.15)', bordercolor: '#FF453A', borderwidth: 1, borderpad: 3
                }},
                {{
                    xref: 'paper', x: 0.98, y: asset.take_profit,
                    text: `TAKE PROFIT (10x): $${{asset.take_profit.toFixed(2)}}`,
                    showarrow: false, font: {{ color: '#30D158', size: 10, family: 'JetBrains Mono' }},
                    bgcolor: 'rgba(48,209,88,0.15)', bordercolor: '#30D158', borderwidth: 1, borderpad: 3
                }}
            ];

            Plotly.newPlot('plotlyPriceChart', [traceCandles, traceEma20, traceEma50], {{
                template: 'plotly_dark',
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(6, 10, 20, 0.65)',
                margin: {{ l: 20, r: 65, t: 25, b: 25 }},
                xaxis: {{ rangeslider: {{ visible: false }}, gridcolor: 'rgba(255,255,255,0.04)', color: '#8E8E93' }},
                yaxis: {{ side: 'right', gridcolor: 'rgba(255,255,255,0.06)', color: '#8E8E93' }},
                shapes, annotations,
                showlegend: true,
                legend: {{ orientation: 'h', x: 0, y: 1.1, font: {{ color: '#8E8E93', size: 10.5 }} }}
            }}, {{ responsive: true, displayModeBar: false }});

            Plotly.newPlot('plotlyRsiChart', [{{
                x: dates, y: rsi, type: 'scatter', mode: 'lines', name: 'Velocity Oscillator',
                line: {{ color: '#30D158', width: 2 }}
            }}], {{
                template: 'plotly_dark',
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(6, 10, 20, 0.65)',
                margin: {{ l: 20, r: 65, t: 10, b: 20 }},
                xaxis: {{ gridcolor: 'rgba(255,255,255,0.04)', color: '#8E8E93' }},
                yaxis: {{ range: [0, 100], side: 'right', gridcolor: 'rgba(255,255,255,0.06)', color: '#8E8E93' }},
                shapes: [
                    {{ type: 'rect', xref: 'paper', x0: 0, x1: 1, yref: 'y', y0: 70, y1: 100, fillcolor: 'rgba(255, 69, 58, 0.08)', line: {{ width: 0 }} }},
                    {{ type: 'rect', xref: 'paper', x0: 0, x1: 1, yref: 'y', y0: 0, y1: 30, fillcolor: 'rgba(48, 209, 88, 0.08)', line: {{ width: 0 }} }},
                    {{ type: 'line', xref: 'paper', x0: 0, x1: 1, yref: 'y', y0: 50, y1: 50, line: {{ color: 'rgba(255,255,255,0.15)', width: 1, dash: 'dot' }} }}
                ],
                showlegend: false
            }}, {{ responsive: true, displayModeBar: false }});

            const volColors = volumes.map((v, i) => (volAvg[i] && v > volAvg[i]) ? '#30D158' : 'rgba(255, 255, 255, 0.2)');
            Plotly.newPlot('plotlyVolumeChart', [{{
                x: dates, y: volumes, type: 'bar', name: 'Volume', marker: {{ color: volColors }}
            }}], {{
                template: 'plotly_dark',
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(6, 10, 20, 0.65)',
                margin: {{ l: 20, r: 65, t: 10, b: 20 }},
                xaxis: {{ gridcolor: 'rgba(255,255,255,0.04)', color: '#8E8E93' }},
                yaxis: {{ side: 'right', gridcolor: 'rgba(255,255,255,0.06)', color: '#8E8E93' }},
                showlegend: false
            }}, {{ responsive: true, displayModeBar: false }});

            if (dates.length > 0) {{
                const drEl = document.getElementById('chartCandleDateRange');
                if (drEl) drEl.innerText = `${{dates[0]}} to ${{dates[dates.length - 1]}} (${{dates.length}} sessions)`;
            }}
        }}

        window.addEventListener('resize', () => {{
            if (document.getElementById('tab-charts')?.classList.contains('active')) {{
                Plotly.Plots.resize('plotlyPriceChart');
                Plotly.Plots.resize('plotlyRsiChart');
                Plotly.Plots.resize('plotlyVolumeChart');
            }}
        }});

        // =========================================================================
        // GENUINE LIVE DATA UPDATER (ZERO FAKE RANDOM TICKS)
        // =========================================================================
        async function triggerLiveTerminalUpdate() {{
            const icon = document.getElementById('refreshSpinIcon');
            if (icon) icon.classList.add('spin-refresh');

            await fetchRemoteAccessRegistry();
            if (isCurrentDeviceRevoked()) {{
                await evaluateAccessGateState();
                return;
            }}

            let refreshedPayload = null;
            // 1. Try local/tunnel Python yfinance server endpoint
            try {{
                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), 5000);
                const res = await fetch('/api/refresh', {{ method: 'POST', signal: controller.signal }});
                clearTimeout(timeoutId);
                if (res.ok) {{
                    const data = await res.json();
                    if (data && data.tickers && data.tickers.length > 0) refreshedPayload = data;
                }}
            }} catch(e) {{}}

            // 2. Fallback for GitHub Pages: fetch cache-busted ./data/live_vault.json updated by yfinance workflow
            if (!refreshedPayload) {{
                try {{
                    const res = await fetch('./data/live_vault.json?t=' + Date.now());
                    if (res.ok) {{
                        const vj = await res.json();
                        if (vj && vj.vault) {{
                            const dec = decryptVaultPayload(vj.vault, BTT_CIPHER_KEY);
                            if (dec && dec.tickers && dec.tickers.length > 0) refreshedPayload = dec;
                        }}
                    }}
                }} catch(e) {{}}
            }}

            if (refreshedPayload) {{
                applyLivePayloadUpdate(refreshedPayload);
            }}

            updateLastSyncedTimestamp();
            setTimeout(() => {{ if (icon) icon.classList.remove('spin-refresh'); }}, 600);
        }}

        function applyLivePayloadUpdate(newPayload) {{
            const priceMap = new Map();
            CURRENT_TICKERS.forEach(t => priceMap.set(t.ticker, t.price));

            UNIVERSE_PAYLOAD = newPayload;
            CURRENT_TICKERS = [...(newPayload.tickers || [])].sort((a, b) => (b.score - a.score) || ((b.market_cap || 0) - (a.market_cap || 0)));

            CURRENT_TICKERS.slice(0, 30).forEach(t => {{
                const oldP = priceMap.get(t.ticker);
                if (oldP !== undefined && oldP !== t.price) {{
                    flashPriceCell(t.ticker, t.price > oldP);
                }}
            }});

            const navTotal = document.getElementById('navTotalEquities');
            if (navTotal) navTotal.innerText = CURRENT_TICKERS.length.toLocaleString();

            renderRecommendationCards();
            filterUniverseTable();
            populateMarquee();
            initChartSelector();
            populateNews();
            if (ACTIVE_TICKER) selectHeroPick(ACTIVE_TICKER.ticker);
            if (document.getElementById('tab-charts')?.classList.contains('active')) renderActiveChart();
        }}

        function flashPriceCell(ticker, isUp) {{
            const rowCell = document.getElementById(`price-row-${{ticker}}`);
            const cardCell = document.getElementById(`price-card-${{ticker}}`);
            const cls = isUp ? 'price-flash-up' : 'price-flash-down';
            [rowCell, cardCell].forEach(el => {{
                if (el) {{
                    el.classList.remove('price-flash-up', 'price-flash-down');
                    void el.offsetWidth;
                    el.classList.add(cls);
                }}
            }});
        }}

        function updateLastSyncedTimestamp() {{
            const timeEl = document.getElementById('liveLastUpdatedTime');
            if (!timeEl || !UNIVERSE_PAYLOAD?.macro?.last_updated_utc) return;
            const d = new Date(UNIVERSE_PAYLOAD.macro.last_updated_utc);
            if (!isNaN(d.getTime())) {{
                timeEl.innerText = d.toISOString().replace('T', ' ').substring(0, 16) + ' UTC';
            }}
        }}

        function populateNews() {{
            const container = document.getElementById('newsGridContainer');
            if (!container || !UNIVERSE_PAYLOAD) return;
            const newsItems = UNIVERSE_PAYLOAD.news || [];
            let html = '';
            newsItems.forEach(n => {{
                const tagColor = n.sentiment === 'BULLISH' ? 'var(--green-bull)' : 'var(--blue-glow)';
                html += `
                    <div class="news-card">
                        <div>
                            <div class="news-meta">
                                <span>${{n.source}} • ${{n.time}}</span>
                                <span class="badge-pill" style="background: rgba(255,255,255,0.06); color: ${{tagColor}};">${{n.sentiment}}</span>
                            </div>
                            <div class="news-headline" style="margin-top: 10px;">${{n.headline}}</div>
                        </div>
                        <div class="news-footer" style="margin-top: 12px;">
                            <span style="font-weight: 700; color: var(--cyan-accent); font-family: 'JetBrains Mono', monospace;">${{n.ticker}}</span>
                            <span style="color: var(--green-bull); font-size: 11px;">Institutional Wire</span>
                        </div>
                    </div>
                `;
            }});
            container.innerHTML = html;
        }}

        function updateTerminalClocks() {{
            const now = new Date();
            const ukTimeStr = now.toLocaleTimeString('en-GB', {{ timeZone: 'Europe/London', hour12: false }});
            const [hh, mm] = ukTimeStr.split(':').map(Number);
            const totalMins = (hh * 60) + mm;
            const isLocked = (totalMins >= 840 && totalMins <= 930);
            const dot = document.getElementById('ukLockDot');
            const txt = document.getElementById('ukLockStatusText');
            if (dot && txt) {{
                if (isLocked) {{
                    dot.className = 'uk-lock-indicator locked';
                    txt.innerText = `LOCKED (${{ukTimeStr}} UK - HIGH VOLATILITY)`;
                    txt.style.color = 'var(--red-bear)';
                }} else {{
                    dot.className = 'uk-lock-indicator';
                    txt.innerText = `ACTIVE (${{ukTimeStr}} UK)`;
                    txt.style.color = '#FFF';
                }}
            }}
        }}

        let terminalInitialized = false;
        function initializeAuthorizedTerminal() {{
            if (terminalInitialized) return;
            terminalInitialized = true;

            UNIVERSE_PAYLOAD = decryptVaultPayload(BTT_ENCRYPTED_VAULT, BTT_CIPHER_KEY) || {{ macro: {{}}, news: [], tickers: [], charts: {{}} }};
            CURRENT_TICKERS = [...(UNIVERSE_PAYLOAD.tickers || [])].sort((a, b) => (b.score - a.score) || ((b.market_cap || 0) - (a.market_cap || 0)));

            const devKeyEl = document.getElementById('securityActiveDeviceKey');
            if (devKeyEl) devKeyEl.innerText = CURRENT_DEVICE_KEY;

            const navTotal = document.getElementById('navTotalEquities');
            if (navTotal) navTotal.innerText = CURRENT_TICKERS.length.toLocaleString();

            updateLastSyncedTimestamp();
            populateMarquee();
            renderRecommendationCards();
            filterUniverseTable();
            initChartSelector();
            populateNews();

            const topActionable = FILTERED_ITEMS[0] || CURRENT_TICKERS[0];
            if (topActionable) selectHeroPick(topActionable.ticker);

            updateTerminalClocks();
            setInterval(updateTerminalClocks, 1000);
            setInterval(triggerLiveTerminalUpdate, 60000);
            renderAdminStatusUI();

            // Background sync on open to check remote live_vault & access_registry
            triggerLiveTerminalUpdate();
        }}

        window.addEventListener('DOMContentLoaded', async () => {{
            await fetchRemoteAccessRegistry();
            await evaluateAccessGateState();
        }});
    </script>
</body>
</html>
"""

    final_html = head_prefix + extra_css + body_html
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(final_html)

    print(f"[BUILD] Generated {INDEX_PATH} ({os.path.getsize(INDEX_PATH):,} bytes) cleanly!")


if __name__ == "__main__":
    build_html()
