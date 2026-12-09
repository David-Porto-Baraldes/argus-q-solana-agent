"""FastAPI + Model Context Protocol (MCP 2025-06-18) + Solana Actions (sRFC 31) Server for Argus Q."""

from __future__ import annotations

import json
from fractions import Fraction
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field

from argus_q.agent_runtime import COINGECKO_ATTRIBUTION, ArgusAutonomousAgent
from argus_q.grounding_engine import EvidenceLedger, verify_narrative_grounding
from argus_q.solana_onchain import (
    build_unsigned_agent_memo_blink_tx,
    is_valid_solana_pubkey,
    render_agent_decision_svg_card,
)
from argus_q.ui_html import ARGUS_DASHBOARD_HTML

ACTION_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,POST,PUT,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, Content-Encoding, Accept-Encoding, X-Action-Version, X-Blockchain-Ids",
    "Access-Control-Expose-Headers": "X-Action-Version, X-Blockchain-Ids",
    "X-Action-Version": "2.2",
    "X-Blockchain-Ids": "solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp",
}

app = FastAPI(
    title="Argus Q — Autonomous Zero-Hallucination Solana + CoinGecko AI Agent & MCP Server",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Action-Version", "X-Blockchain-Ids"],
)

agent = ArgusAutonomousAgent()


class MissionRequest(BaseModel):
    prompt: str = Field(
        default="Audit SOL, JUP, BONK and WIF for $2,500 DEX slippage and SPL freeze authorities",
        max_length=600,
    )


class CycleRequest(BaseModel):
    mints: list[str] | None = None
    wallet_address: str | None = None
    clip_usd: int = Field(default=2500, ge=50, le=250000)


class SolanaActionPostRequest(BaseModel):
    account: str


@app.get("/", response_class=HTMLResponse)
async def dashboard_ui() -> HTMLResponse:
    return HTMLResponse(content=ARGUS_DASHBOARD_HTML)


@app.get("/health")
async def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "agent": "Argus Q Autonomous Solana + CoinGecko Sentinel",
        "version": "1.0.0",
        "coingecko_tier": agent.cg_tier,
        "cycles_executed": agent.cycles_executed,
        "merkle_root_sha256": agent.decision_tree.root_hex(),
        "mcp_endpoint": "/mcp",
        "solana_actions_manifest": "/actions.json",
        "attribution": COINGECKO_ATTRIBUTION,
    }


@app.post("/api/v1/mission")
async def api_execute_mission(req: MissionRequest) -> dict[str, Any]:
    return await agent.execute_research_mission(req.prompt)


@app.post("/api/v1/sentinel/cycle")
async def api_sentinel_cycle(req: CycleRequest) -> dict[str, Any]:
    return await agent.run_autonomous_sentinel_cycle(
        mints=req.mints,
        wallet_address=req.wallet_address,
        clip_usd=req.clip_usd,
    )


@app.get("/api/v1/decisions")
async def api_recent_decisions() -> dict[str, Any]:
    return {
        "merkle_root_sha256": agent.decision_tree.root_hex(),
        "entries": agent.decision_tree.recent_entries(20),
        "attribution": COINGECKO_ATTRIBUTION,
    }


@app.post("/api/v1/firewall-demo")
async def api_firewall_demo() -> dict[str, Any]:
    """Demonstrates Argus Q's deterministic Hallucination Firewall quarantining an invented number."""
    ledger = EvidenceLedger()
    ledger.record(
        provider="coingecko_api",
        endpoint="GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112",
        field_path="data.attributes.price_usd",
        label="SOL USD Price",
        display_value="142.50",
        q_val=Fraction(14250, 100),
    )
    adversarial_draft = "SOL trades at $142.50 [CG#1], but an ungrounded model invented $999,999.42 reserve depth."
    return verify_narrative_grounding(adversarial_draft, ledger)


# ==============================================================================
# Solana Actions & Blinks (sRFC 31) On-Chain Autonomous Decision Attestation
# ==============================================================================


@app.options("/actions.json")
@app.options("/api/actions/attest")
async def solana_actions_options() -> Response:
    return Response(status_code=204, headers=ACTION_HEADERS)


@app.get("/actions.json")
async def solana_actions_manifest() -> JSONResponse:
    body = {
        "rules": [
            {"pathPattern": "/attest", "apiPath": "/api/actions/attest"},
            {"pathPattern": "/api/actions/**", "apiPath": "/api/actions/**"},
        ]
    }
    return JSONResponse(content=body, headers=ACTION_HEADERS)


@app.get("/api/actions/card.svg")
async def solana_action_svg_card(
    symbol: str = Query("SOL"),
    action: str = Query("HOLD_VERIFIED_LIQUID"),
    price: str = Query("0.00"),
    reserve: str = Query("0.00"),
    slot: int = Query(0),
) -> Response:
    svg = render_agent_decision_svg_card(
        symbol=symbol,
        action_code=action,
        price_usd=price,
        reserve_usd=reserve,
        merkle_root=agent.decision_tree.root_hex(),
        slot=slot,
    )
    return Response(content=svg, media_type="image/svg+xml", headers=ACTION_HEADERS)


@app.get("/api/actions/attest")
async def get_solana_action_attest(
    request: Request,
    symbol: str = Query("SOL"),
    action: str = Query("HOLD_VERIFIED_LIQUID"),
    root: str = Query(""),
) -> JSONResponse:
    base_url = str(request.base_url).rstrip("/")
    eff_root = root or agent.decision_tree.root_hex()[:16]
    payload = {
        "type": "action",
        "icon": f"{base_url}/api/actions/card.svg?symbol={symbol}&action={action}",
        "title": f"Argus Q Autonomous Attestation: {symbol} -> {action}",
        "description": (
            f"Stamp Argus Q's zero-hallucination CoinGecko + Solana Mainnet decision ({symbol}: {action}, "
            f"RFC 6962 Merkle root {eff_root}) on-chain via SPL Memo v2. Data Powered by CoinGecko API."
        ),
        "label": f"Attest {symbol} Decision On-Chain",
    }
    return JSONResponse(content=payload, headers=ACTION_HEADERS)


@app.post("/api/actions/attest")
async def post_solana_action_attest(
    req: SolanaActionPostRequest,
    symbol: str = Query("SOL"),
    action: str = Query("HOLD_VERIFIED_LIQUID"),
    root: str = Query(""),
) -> JSONResponse:
    if not is_valid_solana_pubkey(req.account):
        raise HTTPException(status_code=400, detail="Invalid Solana account public key")

    bh_res = await agent.solana_rpc("getLatestBlockhash", [{"commitment": "confirmed"}])
    blockhash = ((bh_res or {}).get("value") or {}).get("blockhash") or ""
    if not blockhash:
        raise HTTPException(status_code=502, detail="Unable to fetch Solana blockhash")

    eff_root = root or agent.decision_tree.root_hex()[:16]
    memo = f"ARGUS_Q:{symbol}:{action}:RFC6962_{eff_root}"
    tx_b64 = build_unsigned_agent_memo_blink_tx(
        fee_payer_pubkey=req.account,
        recent_blockhash=blockhash,
        memo_text=memo,
    )
    return JSONResponse(
        content={
            "type": "transaction",
            "transaction": tx_b64,
            "message": f"Argus Q SPL Memo v2 commitment ready ({memo}) — Powered by CoinGecko API",
        },
        headers=ACTION_HEADERS,
    )


# ==============================================================================
# Model Context Protocol (MCP 2025-06-18 Streamable HTTP Server: POST /mcp)
# ==============================================================================

MCP_TOOLS = [
    {
        "name": "run_autonomous_sentinel_cycle",
        "description": (
            "Execute a zero-hallucination Observe -> Verify -> Decide -> Act cycle on Solana tokens or a live "
            "wallet using CoinGecko Onchain DEX pools, 12h OHLCV range, and 82-byte binary SPL Mint authorities."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "mints": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of Solana Base58 token mints to audit.",
                },
                "wallet_address": {
                    "type": "string",
                    "description": "Optional Solana Base58 wallet pubkey to inspect live holdings.",
                },
                "clip_usd": {
                    "type": "integer",
                    "default": 2500,
                    "description": "Swap clip size in USD for exact-rational Constant-Product AMM slippage.",
                },
            },
        },
    },
    {
        "name": "execute_grounded_research_mission",
        "description": (
            "Plan and execute a natural-language Solana + CoinGecko research mission where every numeric claim "
            "is citation-bound [CG#k]/[SOL#k]/[Q#k] and verified by the Hallucination Firewall."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Natural-language research or monitoring mission."}
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "discover_solana_megafilter_pools",
        "description": "Discover active long-tail Solana DEX pools via CoinGecko Onchain Megafilter / Trending API.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 6, "minimum": 1, "maximum": 12}
            },
        },
    },
]


@app.get("/mcp/server-card")
async def mcp_server_card() -> dict[str, Any]:
    return {
        "name": "ai.homouniversalis/argus-q-solana-agent",
        "title": "Argus Q — Zero-Hallucination Solana + CoinGecko Autonomous MCP Agent",
        "version": "1.0.0",
        "protocolVersion": "2025-06-18",
        "endpoint": "/mcp",
        "transport": "streamable-http",
        "tools": MCP_TOOLS,
        "attribution": COINGECKO_ATTRIBUTION,
    }


@app.post("/mcp")
async def mcp_jsonrpc_endpoint(request: Request) -> Response:
    body = await request.json()
    rpc_id = body.get("id")
    method = body.get("method", "")
    params = body.get("params") or {}

    if method == "notifications/initialized":
        return Response(status_code=202)

    if method == "initialize":
        return JSONResponse(
            {
                "jsonrpc": "2.0",
                "id": rpc_id,
                "result": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {
                        "name": "argus-q-solana-coingecko-agent",
                        "version": "1.0.0",
                    },
                    "instructions": "Zero-hallucination Solana + CoinGecko autonomous agent. Data Powered by CoinGecko API.",
                },
            }
        )

    if method == "ping":
        return JSONResponse({"jsonrpc": "2.0", "id": rpc_id, "result": {}})

    if method == "tools/list":
        return JSONResponse({"jsonrpc": "2.0", "id": rpc_id, "result": {"tools": MCP_TOOLS}})

    if method == "tools/call":
        tname = params.get("name")
        args = params.get("arguments") or {}
        try:
            if tname == "run_autonomous_sentinel_cycle":
                res = await agent.run_autonomous_sentinel_cycle(
                    mints=args.get("mints"),
                    wallet_address=args.get("wallet_address"),
                    clip_usd=int(args.get("clip_usd", 2500)),
                )
            elif tname == "execute_grounded_research_mission":
                res = await agent.execute_research_mission(str(args.get("prompt", "")))
            elif tname == "discover_solana_megafilter_pools":
                res = await agent.discover_megafilter_opportunities(limit=int(args.get("limit", 6)))
            else:
                return JSONResponse(
                    {
                        "jsonrpc": "2.0",
                        "id": rpc_id,
                        "error": {"code": -32601, "message": f"Unknown MCP tool: {tname}"},
                    }
                )
            return JSONResponse(
                {
                    "jsonrpc": "2.0",
                    "id": rpc_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(res, indent=2)}],
                        "isError": False,
                    },
                }
            )
        except Exception as exc:
            return JSONResponse(
                {
                    "jsonrpc": "2.0",
                    "id": rpc_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Tool execution error: {exc}"}],
                        "isError": True,
                    },
                }
            )

    return JSONResponse(
        {
            "jsonrpc": "2.0",
            "id": rpc_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    )
