"""Periodic Table of AI (17 Elements) & Unified Ecosystem Graph API routes."""

from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

try:
    from backend.auth.stytch_client import authenticate_stytch_session
except ImportError:
    from auth.stytch_client import authenticate_stytch_session

router = APIRouter(tags=["periodic-table-of-ai"])

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
AIPT_PATH = DATA_DIR / "periodic_table_of_ai.json"
GRAPH_PATH = DATA_DIR / "unified_ecosystem_graph.json"


class StackValidationRequest(BaseModel):
    symbols: List[str] = Field(..., min_length=1, max_length=17)
    session_token: Optional[str] = Field(default=None, max_length=2048)
    session_jwt: Optional[str] = Field(default=None, max_length=4096)


@lru_cache(maxsize=1)
def _load_aipt() -> Dict[str, Any]:
    if not AIPT_PATH.is_file():
        return {"element_count": 0, "elements": [], "gemini4_models": [], "council_agents": []}
    return json.loads(AIPT_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _load_graph() -> Dict[str, Any]:
    if not GRAPH_PATH.is_file():
        return {}
    return json.loads(GRAPH_PATH.read_text(encoding="utf-8"))


@router.get("/api/ai-elements")
async def list_ai_elements(
    q: Optional[str] = Query(default=None, max_length=120),
    row: Optional[int] = Query(default=None, ge=1, le=4),
    family: Optional[str] = Query(default=None, max_length=16),
    block: Optional[str] = Query(default=None, max_length=8),
    model: Optional[str] = Query(default=None, max_length=64),
    council_owner: Optional[str] = Query(default=None, max_length=16),
    gate: Optional[str] = Query(default=None, max_length=64),
):
    """List and filter all 17 AI Periodic Table elements, 4 Gemini 4 models, and 3 Council agents."""
    manifest = _load_aipt()
    items = manifest.get("elements", [])
    query = (q or "").strip().lower()

    filtered = []
    for el in items:
        if row is not None and el.get("row_number") != row:
            continue
        if family and el.get("family_code", "").upper() != family.strip().upper():
            continue
        if block and el.get("block_code", "").lower() != block.strip().lower():
            continue
        if model and model.strip().lower() not in el.get("gemini_model_id", "").lower():
            continue
        if council_owner and el.get("council_owner", "").upper() != council_owner.strip().upper():
            continue
        if gate and el.get("governance_gate", "").upper() != gate.strip().upper():
            continue
        if query:
            hay = " ".join(
                [
                    el.get("symbol", ""),
                    el.get("name", ""),
                    el.get("validation_rule", ""),
                    el.get("anchor_card_id", ""),
                    el.get("anchor_card_name", ""),
                    el.get("gemini_model", ""),
                ]
            ).lower()
            if query not in hay:
                continue
        filtered.append(el)

    return {
        "spec_id": manifest.get("spec_id", "01.ECO-AIPT-001"),
        "version": manifest.get("version", "2026.16.4-APEX"),
        "total": len(filtered),
        "element_count": manifest.get("element_count", 17),
        "elements": filtered,
        "gemini4_models": manifest.get("gemini4_models", []),
        "council_agents": manifest.get("council_agents", []),
        "governance_gates": manifest.get("governance_gates", []),
    }


@router.get("/api/ai-elements/{symbol}")
async def get_ai_element(symbol: str):
    """Retrieve a single AI Periodic Table element by symbol (PR..TH)."""
    target = symbol.strip().upper()
    for el in _load_aipt().get("elements", []):
        if el.get("symbol", "").upper() == target:
            return el
    raise HTTPException(status_code=404, detail=f"AI Element '{symbol}' not found")


@router.post("/api/ai-elements/validate-stack")
async def validate_ai_architecture_stack(payload: StackValidationRequest):
    """Run GA-01 safety validation and Stytch Tier 1 HITL check on an AI Element stack."""
    manifest = _load_aipt()
    by_sym = {e["symbol"].upper(): e for e in manifest.get("elements", [])}
    chosen = []
    unknown = []
    for raw_sym in payload.symbols:
        sym = raw_sym.strip().upper()
        if sym in by_sym:
            if by_sym[sym] not in chosen:
                chosen.append(by_sym[sym])
        else:
            unknown.append(raw_sym)

    if unknown:
        raise HTTPException(status_code=422, detail=f"Unknown AI Element symbols: {unknown}")

    sym_set = {e["symbol"] for e in chosen}
    violations: List[str] = []
    if ("AG" in sym_set or "MA" in sym_set) and not ({"GR", "RT"} <= sym_set):
        missing = sorted({"GR", "RT"} - sym_set)
        violations.append(
            f"GA-01 BLOCK: Agentic elements require Guardrails (GR) and Red Teaming (RT); missing {missing}"
        )
    if "FT" in sym_set and "RG" not in sym_set:
        violations.append("AA-01 WARNING: Fine-tuning (FT) without RAG (RG) risks stale canon drift")

    needs_hitl = any(
        e.get("governance_gate") in {"STRICT_CANON_LOCK", "TIER_1_HITL"} for e in chosen
    )
    stytch_verified = False
    if payload.session_token or payload.session_jwt:
        sess = authenticate_stytch_session(
            session_token=payload.session_token,
            session_jwt=payload.session_jwt,
        )
        stytch_verified = "TIER_1_HITL" in sess.get("authorized_gates", [])

    if any(v.startswith("GA-01 BLOCK") for v in violations):
        verdict = "GA-01_BLOCK"
    elif needs_hitl and not stytch_verified:
        verdict = "STEP_UP_REQUIRED"
    else:
        verdict = "GA-01_APPROVED"

    return {
        "verdict": verdict,
        "selected_symbols": [e["symbol"] for e in chosen],
        "violations": violations,
        "requires_stytch_hitl": needs_hitl,
        "stytch_hitl_verified": stytch_verified,
        "gemini4_models": sorted({e["gemini_model"] for e in chosen}),
        "hustle_anchor_cards": sorted({e["anchor_card_id"] for e in chosen}),
        "council_owners": sorted({e["council_owner"] for e in chosen}),
    }


@router.get("/api/ecosystem/graph")
async def get_unified_ecosystem_graph():
    """Return the unified SHA-256 ecosystem graph across Agents, Skills, Elements, Models, and Tools."""
    return _load_graph()
