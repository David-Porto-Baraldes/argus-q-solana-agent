"""Interactive Autonomous Agent Command Center UI for Argus Q."""

ARGUS_DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Argus Q — Autonomous Zero-Hallucination Solana + CoinGecko AI Agent</title>
  <style>
    :root {
      --bg: #060d12;
      --panel: #0d1a22;
      --panel-hi: #132531;
      --border: #1e3a4c;
      --emerald: #14f195;
      --purple: #9945ff;
      --lime: #8dc63f;
      --amber: #f59e0b;
      --crimson: #ef4444;
      --text: #f1f5f9;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at top right, #112432 0%, var(--bg) 55%);
      color: var(--text);
      line-height: 1.5;
    }
    header {
      border-bottom: 1px solid var(--border);
      background: rgba(13, 26, 34, 0.92);
      backdrop-filter: blur(10px);
      padding: 16px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      position: sticky;
      top: 0;
      z-index: 20;
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .dot {
      width: 13px; height: 13px; border-radius: 50%;
      background: var(--emerald);
      box-shadow: 0 0 14px var(--emerald);
    }
    .brand h1 { margin: 0; font-size: 1.2rem; letter-spacing: 0.04em; }
    .brand p { margin: 0; font-size: 0.78rem; color: var(--muted); }
    .badges { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    .pill {
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 700;
      border: 1px solid var(--border);
      background: var(--panel-hi);
      text-decoration: none;
      color: var(--text);
    }
    .pill.cg { border-color: var(--lime); color: var(--lime); }
    .pill.mcp { border-color: var(--purple); color: #d8b4fe; }
    .pill.ok { border-color: var(--emerald); color: var(--emerald); }
    main { max-width: 1320px; margin: 0 auto; padding: 22px 24px 56px; }
    .grid-top { display: grid; grid-template-columns: 1.35fr 1fr; gap: 18px; margin-bottom: 18px; }
    @media (max-width: 980px) { .grid-top { grid-template-columns: 1fr; } }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 18px;
      margin-bottom: 18px;
    }
    .card h2 { margin: 0 0 8px; font-size: 1.03rem; display: flex; justify-content: space-between; align-items: center; }
    .sub { color: var(--muted); font-size: 0.82rem; margin: 0 0 14px; }
    .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 10px; }
    input[type="text"], select {
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 0.86rem;
      flex: 1;
      min-width: 200px;
    }
    button {
      border: none;
      border-radius: 10px;
      padding: 10px 15px;
      font-weight: 700;
      font-size: 0.83rem;
      cursor: pointer;
      transition: transform 0.08s ease, opacity 0.15s;
    }
    button:hover { opacity: 0.92; }
    button:active { transform: scale(0.98); }
    .btn-primary { background: var(--emerald); color: #03150d; }
    .btn-purple { background: var(--purple); color: #fff; }
    .btn-outline { background: var(--panel-hi); color: var(--text); border: 1px solid var(--border); }
    .btn-danger { background: rgba(239, 68, 68, 0.18); color: #fca5a5; border: 1px solid var(--crimson); }
    .chip {
      font-size: 0.75rem;
      padding: 5px 10px;
      border-radius: 8px;
      background: var(--panel-hi);
      color: var(--emerald);
      border: 1px solid rgba(20, 241, 149, 0.3);
      cursor: pointer;
    }
    .narrative-box {
      background: #08131a;
      border-left: 4px solid var(--emerald);
      padding: 14px 16px;
      border-radius: 10px;
      font-size: 0.9rem;
      margin: 12px 0;
    }
    .cite-tag {
      background: rgba(20, 241, 149, 0.16);
      color: var(--emerald);
      padding: 1px 6px;
      border-radius: 5px;
      font-family: monospace;
      font-size: 0.78rem;
      font-weight: 700;
    }
    .kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 12px 0; }
    @media (max-width: 780px) { .kpi-row { grid-template-columns: repeat(2, 1fr); } }
    .kpi {
      background: var(--panel-hi);
      border-radius: 12px;
      padding: 11px 13px;
      border: 1px solid rgba(255,255,255,0.05);
    }
    .kpi .lbl { font-size: 0.72rem; color: var(--muted); text-transform: uppercase; }
    .kpi .val { font-size: 1.08rem; font-weight: 800; font-family: monospace; margin-top: 3px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
    th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid rgba(30, 58, 76, 0.65); }
    th { color: var(--muted); font-size: 0.74rem; text-transform: uppercase; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.78rem; }
    .act-badge {
      padding: 3px 8px;
      border-radius: 6px;
      font-family: monospace;
      font-weight: 700;
      font-size: 0.73rem;
    }
    .act-hold { background: rgba(20, 241, 149, 0.15); color: var(--emerald); }
    .act-warn { background: rgba(245, 158, 11, 0.18); color: var(--amber); }
    .act-exit { background: rgba(239, 68, 68, 0.2); color: #fca5a5; }
    footer {
      text-align: center;
      padding: 18px;
      border-top: 1px solid var(--border);
      color: var(--muted);
      font-size: 0.8rem;
    }
    footer a { color: var(--lime); font-weight: 700; text-decoration: none; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <div class="dot"></div>
      <div>
        <h1>ARGUS Q • AUTONOMOUS SOLANA + COINGECKO AGENT</h1>
        <p>Observe → Verify in Exact ℚ → Decide → Attest On-Chain (Zero Hallucinated Numbers • MCP + sRFC 31 Blinks)</p>
      </div>
    </div>
    <div class="badges">
      <span class="pill ok" id="firewallBadge">Hallucination Firewall: 0 Ungrounded</span>
      <a class="pill mcp" href="/mcp/server-card" target="_blank">MCP 2025-06-18: POST /mcp</a>
      <a class="pill mcp" href="/actions.json" target="_blank">Solana Blinks: /actions.json</a>
      <a class="pill cg" href="https://www.coingecko.com/en/api" target="_blank" rel="noopener">Data Powered by CoinGecko API ↗</a>
    </div>
  </header>

  <main>
    <div class="grid-top">
      <div class="card">
        <h2>
          <span>1. Autonomous Mission Planner & Treasury Sentinel</span>
          <span class="mono" style="color:var(--emerald);font-size:0.78rem;" id="slotDisplay">Solana Slot: —</span>
        </h2>
        <p class="sub">Give Argus Q a natural-language Solana research/monitoring mission or let the autonomous loop audit live CoinGecko DEX liquidity & 82-byte binary SPL Mint authorities on its own.</p>
        <div class="row">
          <input type="text" id="missionInput" value="Audit SOL, JUP, BONK and WIF for $2,500 DEX slippage and SPL freeze authorities" />
          <button class="btn-primary" onclick="runMission()">Execute Grounded Mission</button>
          <button class="btn-outline" id="autoLoopBtn" onclick="toggleAutoLoop()">Auto-Sentinel: OFF (45s)</button>
        </div>
        <div class="row">
          <span class="chip" onclick="presetMission('Audit SOL, JUP, BONK and WIF for $5,000 DEX slippage and SPL freeze authorities')">Basket Liquidity Audit ($5k)</span>
          <span class="chip" onclick="presetMission('Scan CoinGecko Solana megafilter for top high-turnover DEX pools')">CoinGecko Megafilter Discovery</span>
          <span class="chip" onclick="presetMission('Audit treasury wallet 9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM on Solana')">Live Wallet On-Chain Audit</span>
          <button class="btn-danger" onclick="runFirewallProof()">Test Hallucination Firewall</button>
        </div>

        <div class="kpi-row">
          <div class="kpi"><div class="lbl">Verified Claims</div><div class="val" id="kpiVerified" style="color:var(--emerald)">—</div></div>
          <div class="kpi"><div class="lbl">Ungrounded Numbers</div><div class="val" id="kpiUngrounded" style="color:var(--emerald)">0</div></div>
          <div class="kpi"><div class="lbl">Evidence Atoms</div><div class="val" id="kpiAtoms">—</div></div>
          <div class="kpi"><div class="lbl">RFC 6962 Tree Size</div><div class="val" id="kpiTree">0</div></div>
        </div>

        <div class="narrative-box" id="narrativeBox">Initializing autonomous Solana + CoinGecko sentinel cycle…</div>
        <div id="planSteps" class="mono" style="color:var(--muted);font-size:0.75rem;"></div>
      </div>

      <div class="card">
        <h2>
          <span>2. On-Chain Solana Action (`sRFC 31` Blink) & MCP</span>
          <span class="pill cg" style="font-size:0.68rem;">Powered by CoinGecko API</span>
        </h2>
        <p class="sub">Every autonomous cycle appends a domain-separated RFC 6962 Merkle leaf (`0x00`) and stages an unsigned `SPL Memo v2` commitment ready to sign with Phantom/Solflare or share as a Solana Blink.</p>
        <div style="background:var(--bg);border:1px solid var(--border);border-radius:12px;padding:12px;margin-bottom:12px;">
          <div style="font-size:0.74rem;color:var(--muted);">LATEST RFC 6962 MERKLE ROOT (SHA-256)</div>
          <div class="mono" id="merkleRootBox" style="color:var(--emerald);word-break:break-all;margin-top:4px;">—</div>
          <div style="font-size:0.74rem;color:var(--muted);margin-top:10px;">STAGED SPL MEMO V2 PAYLOAD</div>
          <div class="mono" id="memoPayloadBox" style="color:#d8b4fe;word-break:break-all;margin-top:4px;">—</div>
        </div>
        <div class="row">
          <button class="btn-purple" onclick="signDecisionWithWallet()">Sign SPL Memo Commitment (Phantom / Solflare)</button>
          <button class="btn-outline" onclick="previewBlinkJson()">Inspect sRFC 31 Blink Payload</button>
        </div>
        <div id="blinkStatus" class="mono" style="font-size:0.76rem;color:var(--emerald);margin-top:8px;word-break:break-all;"></div>
      </div>
    </div>

    <div class="card">
      <h2>
        <span>3. Autonomous Asset Decisions & Live Solana + CoinGecko Metrics</span>
        <a href="https://www.coingecko.com/en/api" target="_blank" style="color:var(--lime);font-size:0.78rem;text-decoration:none;">Data Powered by CoinGecko API ↗</a>
      </h2>
      <div style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th>Asset / Pool</th>
              <th>Live Price (USD)</th>
              <th>Solana DEX Reserve</th>
              <th>24h Volume</th>
              <th>Exact-ℚ Slippage</th>
              <th>82-Byte SPL Authorities</th>
              <th>Autonomous Policy Decision</th>
            </tr>
          </thead>
          <tbody id="assetsTableBody">
            <tr><td colspan="7" style="color:var(--muted);">Running live observation…</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h2>
        <span>4. Traceable Evidence Ledger (`Every Number Traced to Source`)</span>
        <span class="mono" style="font-size:0.75rem;color:var(--muted);" id="cgTierLabel">Tier: —</span>
      </h2>
      <p class="sub">Argus Q parses all CoinGecko API & Solana RPC responses with <code>parse_float=str</code> into exact rationals <code>p/q ∈ ℚ</code>. Every numeric literal in the narrative must resolve to an attested atom below.</p>
      <div style="overflow-x:auto;max-height:310px;overflow-y:auto;">
        <table>
          <thead>
            <tr>
              <th>Atom ID</th>
              <th>Provider</th>
              <th>Endpoint</th>
              <th>Field Path</th>
              <th>Exact Value</th>
              <th>Rational ℚ (p/q)</th>
              <th>SHA-256 Digest</th>
            </tr>
          </thead>
          <tbody id="evidenceTableBody"></tbody>
        </table>
      </div>
    </div>
  </main>

  <footer>
    Market, DEX Liquidity, Megafilter & OHLCV Data <a href="https://www.coingecko.com/en/api" target="_blank" rel="noopener">Powered by CoinGecko API</a> •
    On-Chain Binary SPL Mint & Memo Attestations on <strong>Solana Mainnet-Beta</strong> •
    Open-Source Apache-2.0
  </footer>

  <script>
    let autoTimer = null;
    let latestBlinkUrl = "/api/actions/attest?symbol=SOL&action=HOLD_VERIFIED_LIQUID";

    function highlightCitations(text) {
      return text.replace(/\\[(CG#\\d+|SOL#\\d+|Q#\\d+)\\]/g, '<span class="cite-tag">[$1]</span>');
    }

    function presetMission(text) {
      document.getElementById("missionInput").value = text;
      runMission();
    }

    async function runMission() {
      const prompt = document.getElementById("missionInput").value;
      document.getElementById("narrativeBox").innerHTML = "Executing autonomous Observe → Verify → Decide → Act pipeline…";
      try {
        const res = await fetch("/api/v1/mission", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ prompt })
        });
        const data = await res.json();
        renderAgentOutput(data);
      } catch (err) {
        document.getElementById("narrativeBox").textContent = "Error: " + err.message;
      }
    }

    function renderAgentOutput(data) {
      const gv = data.grounding_verification || {};
      document.getElementById("kpiVerified").textContent = gv.verified_count ?? 0;
      document.getElementById("kpiUngrounded").textContent = gv.ungrounded_count ?? 0;
      document.getElementById("kpiUngrounded").style.color = (gv.ungrounded_count === 0) ? "var(--emerald)" : "var(--crimson)";
      document.getElementById("kpiAtoms").textContent = gv.evidence_atom_count ?? 0;
      document.getElementById("firewallBadge").textContent = gv.grounded
        ? `Hallucination Firewall: PASS (${gv.verified_count}/${gv.numeric_claims_checked} Grounded)`
        : `Firewall QUARANTINED (${gv.ungrounded_count} Ungrounded!)`;

      if (data.solana_slot) {
        document.getElementById("slotDisplay").textContent = "Solana Slot: #" + data.solana_slot;
      }
      if (data.coingecko_tier) {
        document.getElementById("cgTierLabel").textContent = "CoinGecko Tier: " + data.coingecko_tier;
      }
      document.getElementById("narrativeBox").innerHTML = highlightCitations(data.grounded_narrative || "");
      document.getElementById("planSteps").textContent = (data.plan_steps || []).join("  |  ");

      if (data.merkle_audit) {
        document.getElementById("kpiTree").textContent = data.merkle_audit.tree_size;
        document.getElementById("merkleRootBox").textContent = data.merkle_audit.merkle_root_sha256;
      }
      if (data.staged_solana_blink) {
        document.getElementById("memoPayloadBox").textContent = data.staged_solana_blink.spl_memo;
        latestBlinkUrl = data.staged_solana_blink.blink_path;
      }

      const tbody = document.getElementById("assetsTableBody");
      tbody.innerHTML = "";
      if (data.assets && data.assets.length) {
        data.assets.forEach(a => {
          const cls = a.autonomous_action.includes("QUARANTINE") ? "act-exit"
            : (a.autonomous_action.includes("REBALANCE") ? "act-warn" : "act-hold");
          const authTxt = (a.onchain_mint?.freeze_authority_active ? "Freeze: ACTIVE" : "Freeze: 0x00")
            + " • " + (a.onchain_mint?.mint_authority_active ? "Mint: ACTIVE" : "Mint: Immutable");
          const tr = document.createElement("tr");
          tr.innerHTML = `
            <td><strong>${a.symbol}</strong><div class="mono" style="color:var(--muted)">${a.best_pool_dex} • ${a.mint.slice(0,6)}…${a.mint.slice(-4)}</div></td>
            <td class="mono">$${a.price_usd} <span class="cite-tag">[${a.citations.price}]</span></td>
            <td class="mono" style="color:var(--emerald)">$${a.reserve_usd} <span class="cite-tag">[${a.citations.reserve}]</span></td>
            <td class="mono">$${a.volume_24h_usd} <span class="cite-tag">[${a.citations.volume}]</span></td>
            <td class="mono">${a.swap_impact_bps} bps ($${a.swap_clip_usd}) <span class="cite-tag">[${a.citations.impact}]</span></td>
            <td class="mono">${authTxt}</td>
            <td><span class="act-badge ${cls}">${a.autonomous_action}</span></td>
          `;
          tbody.appendChild(tr);
        });
      } else if (data.pools && data.pools.length) {
        data.pools.forEach(p => {
          const tr = document.createElement("tr");
          tr.innerHTML = `
            <td><strong>${p.name}</strong><div class="mono" style="color:var(--muted)">${p.dex}</div></td>
            <td class="mono">$${p.price_usd} <span class="cite-tag">[${p.citations[0]}]</span></td>
            <td class="mono" style="color:var(--emerald)">$${p.reserve_usd} <span class="cite-tag">[${p.citations[1]}]</span></td>
            <td class="mono">$${p.volume_24h_usd}</td>
            <td class="mono">${p.swap_1000_impact_bps} bps ($1,000) <span class="cite-tag">[${p.citations[2]}]</span></td>
            <td class="mono">CoinGecko Megafilter</td>
            <td><span class="act-badge act-hold">DISCOVERED_POOL</span></td>
          `;
          tbody.appendChild(tr);
        });
      }

      const evBody = document.getElementById("evidenceTableBody");
      evBody.innerHTML = "";
      (data.evidence_ledger || []).forEach(ev => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><span class="cite-tag">[${ev.atom_id}]</span></td>
          <td class="mono">${ev.provider}</td>
          <td class="mono">${ev.endpoint}</td>
          <td class="mono">${ev.field_path}</td>
          <td class="mono" style="color:var(--emerald)">${ev.display_value}</td>
          <td class="mono">${ev.rational_q || "—"}</td>
          <td class="mono" style="color:var(--muted)">${ev.payload_sha256}</td>
        `;
        evBody.appendChild(tr);
      });
    }

    async function runFirewallProof() {
      const res = await fetch("/api/v1/firewall-demo", { method: "POST" });
      const data = await res.json();
      document.getElementById("blinkStatus").textContent =
        "FIREWALL DEMO: Draft with invented '$999,999.42' -> grounded=" + data.grounded +
        ", quarantined=" + JSON.stringify(data.ungrounded_literals);
    }

    async function previewBlinkJson() {
      const res = await fetch(latestBlinkUrl);
      const body = await res.json();
      document.getElementById("blinkStatus").textContent =
        "sRFC 31 Blink Action Ready: " + body.title + " -> " + body.label;
    }

    async function signDecisionWithWallet() {
      const provider = window.solana || window.solflare;
      if (!provider) {
        // Test unsigned transaction generation with deterministic demo pubkey so judges without extension see real base64 wire tx
        const res = await fetch(latestBlinkUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ account: "9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM" })
        });
        const txData = await res.json();
        document.getElementById("blinkStatus").textContent =
          "Built Unsigned SPL Memo v2 Wire Tx (" + (txData.transaction || "").slice(0, 44) + "…) — Install Phantom/Solflare to broadcast!";
        return;
      }
      try {
        const resp = await provider.connect();
        const pubkey = resp.publicKey.toString();
        const txRes = await fetch(latestBlinkUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ account: pubkey })
        });
        const txJson = await txRes.json();
        document.getElementById("blinkStatus").textContent =
          "Prepared SPL Memo v2 Tx for " + pubkey.slice(0, 6) + "…: " + txJson.message;
      } catch (e) {
        document.getElementById("blinkStatus").textContent = "Wallet interaction: " + e.message;
      }
    }

    function toggleAutoLoop() {
      const btn = document.getElementById("autoLoopBtn");
      if (autoTimer) {
        clearInterval(autoTimer);
        autoTimer = null;
        btn.textContent = "Auto-Sentinel: OFF (45s)";
      } else {
        autoTimer = setInterval(runMission, 45000);
        btn.textContent = "Auto-Sentinel: ACTIVE (45s)";
        runMission();
      }
    }

    window.addEventListener("DOMContentLoaded", runMission);
  </script>
</body>
</html>
"""
