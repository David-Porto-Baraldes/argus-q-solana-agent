# 👁️ Argus Q — Autonomous Zero-Hallucination Solana + CoinGecko Onchain Sentinel Agent (`MCP` + `sRFC 31 Blinks` + `RFC 6962 Audit Tree`)

**Autonomous `Observe → Verify in Exact ℚ → Decide → Act` Solana Treasury & DEX Liquidity Agent Guaranteeing `0` Hallucinated Numbers Through Citation-Bound Evidence Atoms, Streamable HTTP MCP (`2025-06-18`) & Verifiable Solana Actions (`sRFC 31`)**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-10b981.svg)](./LICENSE)
[![Data: Powered by CoinGecko API](https://img.shields.io/badge/Data-Powered_by_CoinGecko_API-8dc63f)](https://www.coingecko.com/en/api)
[![Protocol: MCP 2025-06-18 + Solana Blinks](https://img.shields.io/badge/Protocols-MCP_2025--06--18_%2B_sRFC_31-9945FF)](https://modelcontextprotocol.io)
[![Tests: 4/4 Passing](https://img.shields.io/badge/pytest-4%2F4_PASSED-0284c7)](./tests/test_argus_q.py)

> **Superteam Earn × CoinGecko `Long Tail` Hackathon (`AI Agents with CoinGecko Data` Track):**
> `100%` of this standalone repository (`argus-q-solana-agent`) was built **from scratch starting December 9, 2026** (within the Dec 1 – Dec 15, 2026 hackathon window) under **Apache-2.0** specifically for the **AI Agents** lens: *"does it act reliably on its own, and are its answers grounded in data?"* Market, DEX pool, Megafilter & OHLCV data are **[Powered by CoinGecko API](https://www.coingecko.com/en/api)**.
>
> - **🎬 HD 1080p Demo Video (`YouTube` with English Captions):** https://youtu.be/2VdJJtQELcc
> - **🌐 Live Autonomous Agent Command Center:** https://argus-q-solana-agent-952479300704.europe-west1.run.app
> - **🔌 Live Streamable HTTP MCP Endpoint (`2025-06-18`):** `POST https://argus-q-solana-agent-952479300704.europe-west1.run.app/mcp` ([Server Card](https://argus-q-solana-agent-952479300704.europe-west1.run.app/mcp/server-card))
> - **⚡ Live Solana Actions Manifest (`sRFC 31`):** https://argus-q-solana-agent-952479300704.europe-west1.run.app/actions.json

---

## 🎯 Why Argus Q? ("Does It Act Reliably on Its Own, and Are Its Answers Grounded in Data?")

Most crypto "AI agents" fail in live DAO treasury and DeFi operations for two structural reasons:
1. **Invented / Hallucinated Numbers:** Free-form text generators blend stale memory, IEEE-754 floating-point drift, or fabricated pool figures without proving where a single number came from.
2. **Passive Chat Wrappers:** Waiting for a human to ask `"what is SOL price?"` is not autonomous agency.

**Argus Q** solves both with deterministic, verifiable engineering:
- **Autonomous `Observe → Verify → Decide → Act` Loop:** Runs unattended sentinel cycles (auto-ticking or on-demand via REST / MCP) across a Solana DAO basket or any live Solana Base58 wallet (`getBalance` + `getTokenAccountsByOwner`), cross-examining CoinGecko Onchain DEX reserves, 12-hour realized OHLCV volatility, Constant-Product AMM swap impact in exact rationals $p/q \in \mathbb{Q}$, and 82-byte binary `SPL Mint` freeze/mint authorities to emit deterministic policy actions (`HOLD_VERIFIED_LIQUID`, `ACCUMULATE_HIGH_TURNOVER`, `REBALANCE_SLIPPAGE_CAP`, `QUARANTINE_FREEZE_AUTHORITY`).
- **Deterministic Hallucination Firewall (`verify_narrative_grounding`):** Every number pulled from CoinGecko API or Solana RPC is registered as an immutable `EvidenceAtom` (`[CG#1]`, `[SOL#1]`, `[Q#1]`) with its endpoint, JSON path, exact rational $p/q \in \mathbb{Q}$, and SHA-256 payload digest. Before any narrative leaves the agent, the firewall extracts every numeric literal and mathematically verifies **`ungrounded_count == 0`** — quarantining any invented number in `< 1 ms`.
- **RFC 6962 Merkle Audit Log & `sRFC 31` Solana Blinks:** Every autonomous cycle appends a domain-separated leaf (`0x00 || canonical_json`) to an **RFC 6962 Binary Merkle Audit Tree** and stages an unsigned **`SPL Memo v2`** commitment transaction signable in 1 click with Phantom/Solflare or shareable as a Solana Blink.
- **Native Model Context Protocol (`MCP 2025-06-18`):** Any external AI host (Claude Desktop, Cursor, Antigravity, custom agent swarms) can connect directly to `POST /mcp` (`initialize`, `tools/list`, `tools/call`) with zero auth friction.

---

## 📸 Live Autonomous Command Center Screenshots

| 1. Autonomous Sentinel Cycle & Citation-Grounded Narrative | 2. Traceable Evidence Ledger (`[CG#k]` / `[SOL#k]` / `[Q#k]`) |
| :---: | :---: |
| ![Autonomous Sentinel Cycle](./docs/01-autonomous-sentinel-cycle.png) | ![Traceable Evidence Ledger](./docs/02-evidence-ledger-and-mcp.png) |

| 3. CoinGecko Megafilter Discovery & Hallucination Firewall Proof |
| :---: |
| ![Megafilter & Firewall](./docs/03-megafilter-and-firewall.png) |

---

## How Coingecko API is used

CoinGecko API is the live market, DEX liquidity, Megafilter discovery, and OHLCV engine driving **Argus Q** ([`argus_q/agent_runtime.py`](./argus_q/agent_runtime.py)):

1. **Strict Zero-Float Ingestion (`parse_float=str` -> `fractions.Fraction`):**
   - **`GET /onchain/networks/solana/tokens/{mint}`**: Retrieves live USD token price, aggregate Solana DEX pool reserve (`total_reserve_in_usd`), and 24h volume (`volume_usd.h24`), binding each datum to `[CG#k]` evidence atoms.
   - **`GET /onchain/networks/solana/tokens/{mint}/pools`**: Evaluates active `Raydium`, `Orca`, and `Meteora` pools to compute exact Constant-Product AMM slippage ($\Delta x / (R_{\text{quote}} + \Delta x)$) for the agent's configured treasury clip (`$500` – `$250,000`).
   - **`GET /onchain/networks/solana/pools/{pool_address}/ohlcv/hour?limit=12`**: Computes 12-hour realized high-low volatility range in $\mathbb{Q}$.
   - **`GET /onchain/pools/megafilter?networks=solana&checks=good_gt_score`** (with zero-key fallback to **`/onchain/networks/solana/trending_pools`**): Powers autonomous long-tail Solana DEX opportunity discovery (`discover_solana_megafilter_pools` MCP tool).
2. **Server-Side Key Isolation & Public Zero-Key Fallback:**
   `COINGECKO_PRO_API_KEY` stays strictly in server env (`.env` is gitignored); if a judge runs Argus Q locally without an API key, it automatically falls back to CoinGecko's public Onchain v2 endpoints so `README` quickstart works out of the box.
3. **Clear Attribution:**
   **"Data Powered by CoinGecko API"** is displayed across the Command Center header, asset table, footer, SVG Blink cards, and MCP server card per the [CoinGecko Attribution Guide](https://brand.coingecko.com/resources/attribution-guide).

---

## How Solana is used

Solana Mainnet-Beta provides both live onchain state observation and cryptographic decision commitments ([`argus_q/solana_onchain.py`](./argus_q/solana_onchain.py) & [`argus_q/app.py`](./argus_q/app.py)):

1. **Live Wallet Portfolio & 82-Byte Binary `SPL Mint` Surveillance (`getSlot`, `getBalance`, `getTokenAccountsByOwner`, `getAccountInfo`):**
   - Inspects any Solana Base58 treasury wallet's live `SOL` balance and active SPL token holdings.
   - Decodes raw 82-byte binary `SPL Mint` & `Token-2022` account headers on-chain; if `freezeAuthorityOption == 1` on a non-canonical asset, Argus Q autonomously triggers `QUARANTINE_FREEZE_AUTHORITY`.
2. **Solana Actions & Blinks (`sRFC 31`) Decision Commitments (`/actions.json` + `/api/actions/attest`):**
   - Exposes full `X-Action-Version: 2.2` and `X-Blockchain-Ids: solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp` headers plus dynamic `600×600` SVG Decision Cards (`/api/actions/card.svg`).
   - Builds wire-format unsigned Legacy Transactions invoking **`SPL Memo v2` (`MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr`)** (`getLatestBlockhash`) so operators can sign and stamp the agent's cycle ID, policy decision, and **RFC 6962 Merkle Root** onto Solana Mainnet with Phantom or Solflare.

---

## 🚀 Quickstart (Run Locally in 60 Seconds)

```bash
git clone https://github.com/David-Porto-Baraldes/argus-q-solana-agent.git
cd argus-q-solana-agent

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Copy .env.example (works out-of-the-box without a key via public Onchain v2 fallback!)
cp .env.example .env

# Run deterministic unit, Hallucination Firewall, RFC 6962 Merkle & MCP test suite (4/4 tests)
PYTHONPATH=. pytest -v

# Launch Autonomous Command Center & MCP Server at http://127.0.0.1:8080
PYTHONPATH=. uvicorn argus_q.app:app --host 127.0.0.1 --port 8080
```

### Test the Live MCP Server (`POST /mcp`) via `curl`
```bash
curl -s -X POST https://argus-q-solana-agent-952479300704.europe-west1.run.app/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

---

## 📜 Attribution & License

- **Market, DEX Pool, Megafilter & OHLCV Data Powered by [CoinGecko API](https://www.coingecko.com/en/api)**.
- All policy actions, Constant-Product AMM slippage calculations in $\mathbb{Q}$, and RFC 6962 Merkle commitments are deterministic analytics by **Argus Q** (not financial advice).
- Open-sourced under the **Apache License 2.0** ([`LICENSE`](./LICENSE)).
