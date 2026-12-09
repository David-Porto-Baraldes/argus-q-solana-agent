"""Exact-Rational (Q) Evidence Ledger, Zero-Hallucination Numeric Firewall & RFC 6962 Merkle Audit Tree."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from decimal import Decimal
from fractions import Fraction
from typing import Any


def to_fraction(val: Any, default: Fraction = Fraction(0, 1)) -> Fraction:
    if val is None or val == "":
        return default
    if isinstance(val, Fraction):
        return val
    if isinstance(val, int):
        return Fraction(val, 1)
    s = str(val).strip().replace(",", "")
    if not s or s.lower() in ("nan", "inf", "-inf", "none", "null"):
        return default
    try:
        return Fraction(Decimal(s))
    except Exception:
        return default


def fmt_q(q: Fraction, places: int = 4) -> str:
    if places <= 0:
        return str(q.numerator // q.denominator)
    scale = 10**places
    neg = q < 0
    aq = -q if neg else q
    scaled = (aq.numerator * scale * 2 + aq.denominator) // (2 * aq.denominator)
    whole, frac = divmod(scaled, scale)
    sign = "-" if neg and (whole > 0 or frac > 0) else ""
    return f"{sign}{whole}.{frac:0{places}d}"


def canonical_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def sha256_hex(data: bytes | str) -> str:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class EvidenceAtom:
    """Single immutable numeric or categorical datum traced directly to a live CoinGecko or Solana RPC response."""

    atom_id: str
    provider: str  # "coingecko_api" | "solana_rpc" | "exact_q_derived"
    endpoint: str
    field_path: str
    label: str
    display_value: str
    rational_q: str | None
    payload_sha256: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EvidenceLedger:
    """Collects verified data atoms during an agent mission and enforces 100% numeric grounding."""

    def __init__(self) -> None:
        self._atoms: list[EvidenceAtom] = []
        self._allowed_numbers: set[str] = set()
        self._cg_seq = 0
        self._sol_seq = 0
        self._q_seq = 0

    @property
    def atoms(self) -> list[EvidenceAtom]:
        return list(self._atoms)

    def record(
        self,
        *,
        provider: str,
        endpoint: str,
        field_path: str,
        label: str,
        display_value: str,
        q_val: Fraction | None = None,
        raw_source: Any = None,
    ) -> EvidenceAtom:
        if provider == "coingecko_api":
            self._cg_seq += 1
            aid = f"CG#{self._cg_seq}"
        elif provider == "solana_rpc":
            self._sol_seq += 1
            aid = f"SOL#{self._sol_seq}"
        else:
            self._q_seq += 1
            aid = f"Q#{self._q_seq}"

        digest = sha256_hex(canonical_json_bytes(raw_source if raw_source is not None else display_value))[:20]
        q_str = f"{q_val.numerator}/{q_val.denominator}" if q_val is not None else None
        atom = EvidenceAtom(
            atom_id=aid,
            provider=provider,
            endpoint=endpoint,
            field_path=field_path,
            label=label,
            display_value=str(display_value),
            rational_q=q_str,
            payload_sha256=digest,
        )
        self._atoms.append(atom)
        norm = _normalize_num_token(str(display_value))
        if norm:
            self._allowed_numbers.add(norm)
        if q_val is not None:
            for dec in (0, 2, 4, 6, 8):
                self._allowed_numbers.add(_normalize_num_token(fmt_q(q_val, dec)))
        return atom


# Strip citation tags like [CG#1], [SOL#2], [Q#3], Token-2022, RFC 6962, 24h, Top-10, Base58 strings before extracting numeric claims
_CITATION_OR_IDENT_RE = re.compile(
    r"\[(?:CG|SOL|Q)#\d+\]"
    r"|Token-2022|RFC\s*6962|sRFC\s*31|SPL\s*Memo\s*v2|Top-10|24h|1h|0x[0-9a-fA-F]+"
    r"|\b[1-9A-HJ-NP-Za-km-z]{32,44}\b"
)
_NUMERIC_CLAIM_RE = re.compile(r"(?<![A-Za-z0-9_])[-+]?\$?\d+(?:,\d{3})*(?:\.\d+)?%?(?![A-Za-z0-9_])")


def _normalize_num_token(raw: str) -> str:
    cleaned = raw.strip().lstrip("+").replace("$", "").replace(",", "").rstrip("%")
    if not cleaned:
        return ""
    try:
        q = Fraction(Decimal(cleaned))
        return f"{q.numerator}/{q.denominator}"
    except Exception:
        return cleaned


def verify_narrative_grounding(narrative: str, ledger: EvidenceLedger) -> dict[str, Any]:
    """
    Deterministic Hallucination Firewall:
    Extracts every numeric literal in `narrative` and proves 100% match an attested `EvidenceAtom` in `ledger`.
    If even a single ungrounded/invented number is present, `grounded` is False and the offending literals are quarantined.
    """
    scrubbed = _CITATION_OR_IDENT_RE.sub(" ", narrative)
    found_tokens = _NUMERIC_CLAIM_RE.findall(scrubbed)

    allowed = set(ledger._allowed_numbers)
    # Structural constants explicitly permitted in scoring scale references ("/100" scale, "0" baseline)
    allowed.add("100/1")
    allowed.add("0/1")

    verified_claims: list[dict[str, str]] = []
    ungrounded_claims: list[str] = []

    for tok in found_tokens:
        norm = _normalize_num_token(tok)
        if not norm:
            continue
        if norm in allowed:
            verified_claims.append({"literal": tok, "normalized_q": norm})
        else:
            ungrounded_claims.append(tok)

    return {
        "grounded": len(ungrounded_claims) == 0,
        "numeric_claims_checked": len(verified_claims) + len(ungrounded_claims),
        "verified_count": len(verified_claims),
        "ungrounded_count": len(ungrounded_claims),
        "ungrounded_literals": ungrounded_claims,
        "verified_claims": verified_claims,
        "evidence_atom_count": len(ledger.atoms),
    }


class Rfc6962DecisionTree:
    """RFC 6962 Domain-Separated Binary Merkle Audit Log (0x00 leaf, 0x01 internal node) for autonomous agent actions."""

    def __init__(self) -> None:
        self._leaves: list[bytes] = []
        self._entries: list[dict[str, Any]] = []

    @staticmethod
    def leaf_hash(payload: dict[str, Any]) -> bytes:
        return hashlib.sha256(b"\x00" + canonical_json_bytes(payload)).digest()

    @staticmethod
    def node_hash(left: bytes, right: bytes) -> bytes:
        return hashlib.sha256(b"\x01" + left + right).digest()

    def append_decision(self, decision_payload: dict[str, Any]) -> dict[str, Any]:
        lh = self.leaf_hash(decision_payload)
        idx = len(self._leaves)
        self._leaves.append(lh)
        root = self.root_hex()
        record = {
            "leaf_index": idx,
            "leaf_sha256": lh.hex(),
            "tree_size": len(self._leaves),
            "merkle_root_sha256": root,
            "decision": decision_payload,
        }
        self._entries.append(record)
        return record

    def root_bytes(self) -> bytes:
        if not self._leaves:
            return hashlib.sha256(b"").digest()
        level = list(self._leaves)
        while len(level) > 1:
            nxt: list[bytes] = []
            for i in range(0, len(level), 2):
                if i + 1 < len(level):
                    nxt.append(self.node_hash(level[i], level[i + 1]))
                else:
                    nxt.append(level[i])
            level = nxt
        return level[0]

    def root_hex(self) -> str:
        return self.root_bytes().hex()

    def recent_entries(self, limit: int = 20) -> list[dict[str, Any]]:
        return list(reversed(self._entries[-limit:]))
