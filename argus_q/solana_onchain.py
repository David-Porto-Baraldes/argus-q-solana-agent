"""Pure-Stdlib Solana Mainnet/Devnet Codec: 82-Byte Binary SPL Mint Audit & sRFC 31 Autonomous Action Blinks."""

from __future__ import annotations

import base64
import html
import struct
from typing import Any

BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
BASE58_MAP = {ch: idx for idx, ch in enumerate(BASE58_ALPHABET)}

SPL_TOKEN_PROGRAM_ID = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
SPL_TOKEN_2022_PROGRAM_ID = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"
SPL_MEMO_PROGRAM_ID = "MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr"
WRAPPED_SOL_MINT = "So11111111111111111111111111111111111111112"
USDC_SOL_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"


def b58encode(data: bytes) -> str:
    raw = bytes(data)
    leading_zeros = len(raw) - len(raw.lstrip(b"\x00"))
    num = int.from_bytes(raw, "big")
    chars: list[str] = []
    while num > 0:
        num, rem = divmod(num, 58)
        chars.append(BASE58_ALPHABET[rem])
    return ("1" * leading_zeros) + "".join(reversed(chars))


def b58decode_32(addr: str) -> bytes:
    if not isinstance(addr, str) or not (32 <= len(addr.strip()) <= 44):
        raise ValueError("Invalid Solana Base58 address length")
    s = addr.strip()
    leading_zeros = 0
    for ch in s:
        if ch == "1":
            leading_zeros += 1
        else:
            break
    num = 0
    for ch in s:
        val = BASE58_MAP.get(ch)
        if val is None:
            raise ValueError(f"Invalid Base58 character: {ch!r}")
        num = num * 58 + val
    body = b"" if num == 0 else num.to_bytes((num.bit_length() + 7) // 8, "big")
    out = (b"\x00" * leading_zeros) + body
    if len(out) != 32:
        raise ValueError(f"Expected 32-byte Solana key, got {len(out)} bytes")
    return out


def is_valid_solana_pubkey(addr: str) -> bool:
    try:
        b58decode_32(addr)
        return True
    except Exception:
        return False


def decode_spl_mint_binary(raw_b64: str, owner_program: str = SPL_TOKEN_PROGRAM_ID) -> dict[str, Any]:
    raw = base64.b64decode(raw_b64)
    if len(raw) < 82:
        raise ValueError(f"Account data shorter than 82-byte SPL Mint ({len(raw)} bytes)")
    mint_opt = struct.unpack_from("<I", raw, 0)[0]
    mint_auth = raw[4:36]
    supply_atomic = struct.unpack_from("<Q", raw, 36)[0]
    decimals = int(raw[44])
    is_initialized = bool(raw[45])
    freeze_opt = struct.unpack_from("<I", raw, 46)[0]
    freeze_auth = raw[50:82]

    if mint_opt not in (0, 1) or freeze_opt not in (0, 1):
        raise ValueError("Invalid SPL Mint COption tag")

    has_mint = mint_opt == 1
    has_freeze = freeze_opt == 1
    is_t22 = owner_program == SPL_TOKEN_2022_PROGRAM_ID
    return {
        "owner_program": owner_program,
        "is_token_2022": is_t22,
        "has_token2022_extensions": is_t22 and len(raw) > 82,
        "is_initialized": is_initialized,
        "decimals": decimals,
        "supply_atomic": str(supply_atomic),
        "mint_authority_active": has_mint,
        "mint_authority": b58encode(mint_auth) if has_mint else None,
        "freeze_authority_active": has_freeze,
        "freeze_authority": b58encode(freeze_auth) if has_freeze else None,
    }


def encode_compact_u16(n: int) -> bytes:
    if not (0 <= n <= 0xFFFF):
        raise ValueError("compact-u16 out of range")
    out = bytearray()
    rem = n
    while True:
        elem = rem & 0x7F
        rem >>= 7
        if rem == 0:
            out.append(elem)
            break
        out.append(elem | 0x80)
    return bytes(out)


def build_unsigned_agent_memo_blink_tx(
    *,
    fee_payer_pubkey: str,
    recent_blockhash: str,
    memo_text: str,
) -> str:
    """Build unsigned Solana Legacy Transaction invoking SPL Memo v2 for sRFC 31 Solana Actions / Blinks."""
    payer_bytes = b58decode_32(fee_payer_pubkey)
    memo_prog_bytes = b58decode_32(SPL_MEMO_PROGRAM_ID)
    blockhash_bytes = b58decode_32(recent_blockhash)
    if payer_bytes == memo_prog_bytes:
        raise ValueError("Fee payer cannot equal SPL Memo program")

    memo_bytes = memo_text.encode("utf-8")
    if len(memo_bytes) > 566:
        raise ValueError("Memo payload exceeds 566-byte MTU")

    header = bytes([1, 0, 1])
    accounts = encode_compact_u16(2) + payer_bytes + memo_prog_bytes
    ix = (
        bytes([1])
        + encode_compact_u16(1)
        + bytes([0])
        + encode_compact_u16(len(memo_bytes))
        + memo_bytes
    )
    message = header + accounts + blockhash_bytes + encode_compact_u16(1) + ix
    tx_wire = encode_compact_u16(1) + (b"\x00" * 64) + message
    return base64.b64encode(tx_wire).decode("ascii")


def render_agent_decision_svg_card(
    *,
    symbol: str,
    action_code: str,
    price_usd: str,
    reserve_usd: str,
    merkle_root: str,
    slot: int,
) -> str:
    accent = "#14F195" if "HOLD" in action_code or "ACCUMULATE" in action_code else (
        "#EF4444" if "EXIT" in action_code or "BLOCK" in action_code else "#F59E0B"
    )
    sym = html.escape(symbol[:12])
    act = html.escape(action_code[:28])
    pr = html.escape(price_usd)
    res = html.escape(reserve_usd)
    mr = html.escape(merkle_root[:24])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600">
  <rect width="600" height="600" rx="32" fill="#060D12"/>
  <rect x="24" y="24" width="552" height="552" rx="24" fill="#0D1A22" stroke="{accent}" stroke-width="3"/>
  <text x="52" y="84" fill="#14F195" font-family="monospace" font-size="20" font-weight="bold">ARGUS Q • AUTONOMOUS SOLANA AGENT</text>
  <text x="52" y="154" fill="#F8FAFC" font-family="sans-serif" font-size="46" font-weight="800">{sym}</text>
  <rect x="52" y="182" width="496" height="58" rx="12" fill="#142632"/>
  <text x="72" y="220" fill="{accent}" font-family="monospace" font-size="24" font-weight="bold">{act}</text>
  <text x="52" y="300" fill="#94A3B8" font-family="sans-serif" font-size="18">Live Price (CoinGecko Onchain)</text>
  <text x="52" y="336" fill="#F8FAFC" font-family="monospace" font-size="30" font-weight="bold">${pr} USD</text>
  <text x="52" y="398" fill="#94A3B8" font-family="sans-serif" font-size="18">Verified Solana DEX Pool Reserve</text>
  <text x="52" y="434" fill="#14F195" font-family="monospace" font-size="28" font-weight="bold">${res} USD</text>
  <text x="52" y="498" fill="#94A3B8" font-family="monospace" font-size="14">Solana Slot #{slot} • RFC 6962 Root {mr}…</text>
  <text x="52" y="542" fill="#8DC63F" font-family="sans-serif" font-size="16" font-weight="bold">Data Powered by CoinGecko API • Zero Hallucinations</text>
</svg>"""
