"""Unit, Grounding Firewall, RFC 6962 Merkle, MCP 2025-06-18 & Solana Actions sRFC 31 Tests for Argus Q."""

from __future__ import annotations

import base64
import struct
from fractions import Fraction

from fastapi.testclient import TestClient

from argus_q.app import app
from argus_q.grounding_engine import (
    EvidenceLedger,
    Rfc6962DecisionTree,
    verify_narrative_grounding,
)
from argus_q.solana_onchain import (
    b58decode_32,
    build_unsigned_agent_memo_blink_tx,
    decode_spl_mint_binary,
)


def test_hallucination_firewall_accepts_grounded_and_blocks_invented_numbers() -> None:
    ledger = EvidenceLedger()
    a1 = ledger.record(
        provider="coingecko_api",
        endpoint="GET /onchain/networks/solana/tokens/So111...",
        field_path="data.attributes.price_usd",
        label="SOL Price",
        display_value="148.25",
        q_val=Fraction(14825, 100),
    )
    a2 = ledger.record(
        provider="coingecko_api",
        endpoint="GET /onchain/networks/solana/tokens/So111...",
        field_path="data.attributes.total_reserve_in_usd",
        label="SOL Reserve",
        display_value="42500000.00",
        q_val=Fraction(42500000, 1),
    )

    clean = f"SOL trades at $148.25 [{a1.atom_id}] with $42,500,000.00 DEX reserve [{a2.atom_id}] (100/100 verified)."
    res_ok = verify_narrative_grounding(clean, ledger)
    assert res_ok["grounded"] is True
    assert res_ok["ungrounded_count"] == 0

    hallucinated = f"SOL trades at $148.25 [{a1.atom_id}], and our model guesses $88,123.77 tomorrow."
    res_bad = verify_narrative_grounding(hallucinated, ledger)
    assert res_bad["grounded"] is False
    assert "$88,123.77" in res_bad["ungrounded_literals"]


def test_rfc6962_merkle_audit_tree_domain_separation() -> None:
    tree = Rfc6962DecisionTree()
    r0 = tree.append_decision({"cycle": 1, "action": "HOLD_VERIFIED_LIQUID"})
    assert r0["tree_size"] == 1
    r1 = tree.append_decision({"cycle": 2, "action": "REBALANCE_SLIPPAGE_CAP"})
    assert r1["tree_size"] == 2
    assert r0["merkle_root_sha256"] != r1["merkle_root_sha256"]
    assert len(r1["merkle_root_sha256"]) == 64


def test_82_byte_spl_mint_and_srfc31_memo_transaction() -> None:
    auth = b58decode_32("9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM")
    raw = (
        struct.pack("<I", 1)
        + auth
        + struct.pack("<Q", 500_000_000)
        + bytes([9, 1])
        + struct.pack("<I", 1)
        + auth
    )
    decoded = decode_spl_mint_binary(base64.b64encode(raw).decode("ascii"))
    assert decoded["mint_authority_active"] is True
    assert decoded["freeze_authority_active"] is True

    tx_b64 = build_unsigned_agent_memo_blink_tx(
        fee_payer_pubkey="9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM",
        recent_blockhash="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
        memo_text="ARGUS_Q:SOL:HOLD_VERIFIED_LIQUID:RFC6962_12345678",
    )
    raw_tx = base64.b64decode(tx_b64)
    assert raw_tx[0] == 1
    assert len(raw_tx) > 165


def test_mcp_streamable_http_and_solana_actions_headers() -> None:
    client = TestClient(app)

    init_resp = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init_resp.status_code == 200
    assert init_resp.json()["result"]["protocolVersion"] == "2025-06-18"

    tools_resp = client.post("/mcp", json={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    assert tools_resp.status_code == 200
    tool_names = [t["name"] for t in tools_resp.json()["result"]["tools"]]
    assert "run_autonomous_sentinel_cycle" in tool_names
    assert "execute_grounded_research_mission" in tool_names

    act_resp = client.get("/actions.json")
    assert act_resp.status_code == 200
    assert act_resp.headers["x-action-version"] == "2.2"

    blink_get = client.get("/api/actions/attest?symbol=BONK&action=HOLD_VERIFIED_LIQUID")
    assert blink_get.status_code == 200
    assert "Powered by CoinGecko API" in blink_get.json()["description"]

    fw = client.post("/api/v1/firewall-demo")
    assert fw.status_code == 200
    assert fw.json()["grounded"] is False
