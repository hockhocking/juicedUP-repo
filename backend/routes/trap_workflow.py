"""JUICED UP Ω — Event-Driven TRAP Workflow API (/api/v1/trap).

Provides:
  - GET  /api/v1/trap/state   : Pipeline stage specs, scan presets, GCP hint, bounded run history
  - POST /api/v1/trap/execute : Execute 6-stage Physical Card Scan -> Compiled Asset pipeline
  - POST /api/v1/trap/approve : Human-In-The-Loop approval gate transition -> DEPLOYED_DRY_RUN_SUCCESS
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

try:
    from backend.data.trap_workflow import (
        LANGGRAPH_EXECUTION_PATH,
        TRAP_SCAN_PRESETS,
        TRAP_STAGE_SPECS,
        approve_trap_run,
        execute_trap_workflow,
    )
    from backend.routes.chat import _enforce_rate_limit
except ImportError:
    from data.trap_workflow import (
        LANGGRAPH_EXECUTION_PATH,
        TRAP_SCAN_PRESETS,
        TRAP_STAGE_SPECS,
        approve_trap_run,
        execute_trap_workflow,
    )
    from routes.chat import _enforce_rate_limit

router = APIRouter(prefix="/api/v1/trap", tags=["trap-workflow"])

MAX_TRAP_RUNS = 24
_TRAP_RUNS: List[Dict[str, Any]] = []


def _load_json_dict(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
        return loaded if isinstance(loaded, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _load_catalogs() -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    cards_m = _load_json_dict(DATA_DIR / "hustlehack_cards_manifest.json")
    prompts_m = _load_json_dict(DATA_DIR / "prompt_library_master_manifest.json")
    return cards_m.get("cards", []), prompts_m.get("prompts", [])


def _store_run(run_record: Dict[str, Any]) -> None:
    _TRAP_RUNS.append(run_record)
    while len(_TRAP_RUNS) > MAX_TRAP_RUNS:
        _TRAP_RUNS.pop(0)


class TrapExecuteRequest(BaseModel):
    """Input payload to execute the 6-stage TRAP Workflow."""

    card_ids: List[str] = Field(
        default_factory=lambda: ["HH001", "HH006"], min_length=1, max_length=8
    )
    scan_channel: Literal["NFC_TAP", "OPTICAL_QR", "HARDWARE_WEBHOOK"] = "NFC_TAP"
    custom_trigger: str = Field(
        default="Compile enterprise software asset from scanned HustleHack cards",
        min_length=3,
        max_length=400,
    )
    gcp_project_id: Optional[str] = Field(default=None, max_length=64)
    hitl_approved: bool = False


class TrapApproveRequest(BaseModel):
    """Operator approval payload for the Stage 6 HITL Gate."""

    run_id: str = Field(..., min_length=6, max_length=80)
    approver: str = Field(default="operator", min_length=1, max_length=80)
    notes: str = Field(default="", max_length=300)


@router.get("/state")
async def get_trap_state() -> Dict[str, Any]:
    """Return TRAP pipeline topology, NFC presets, GCP config, and bounded recent runs."""
    cards, prompts = _load_catalogs()
    gcp_project = os.getenv("GCP_PROJECT_ID", "").strip() or None
    gcp_location = os.getenv("GCP_LOCATION", "global").strip() or "global"
    return {
        "status": "READY",
        "pipeline": "JUICED_UP_OMEGA_TRAP",
        "mode": "TIER_R_DRY_RUN",
        "gcp_project_id": gcp_project,
        "gcp_default_project_hint": "juicedup-prod",
        "gcp_location": gcp_location,
        "catalog_counts": {
            "cards": len(cards),
            "prompts": len(prompts),
        },
        "execution_path": LANGGRAPH_EXECUTION_PATH,
        "stages": TRAP_STAGE_SPECS,
        "presets": TRAP_SCAN_PRESETS,
        "recent_runs": [
            {
                "run_id": r["run_id"],
                "created_at": r["created_at"],
                "status": r["status"],
                "asset_slug": r["asset_slug"],
                "preview_url": r["preview_url"],
                "hitl_approved": r["hitl_approved"],
                "bundle_sha256": r["bundle_sha256"],
            }
            for r in reversed(_TRAP_RUNS)
        ],
    }


@router.post("/execute")
async def execute_trap_endpoint(
    request: Request, payload: TrapExecuteRequest
) -> Dict[str, Any]:
    """Execute the 6-stage JUICED UP Ω Event-Driven TRAP Workflow."""
    _enforce_rate_limit(request)
    cards, prompts = _load_catalogs()
    gcp_project = (payload.gcp_project_id or "").strip() or (
        os.getenv("GCP_PROJECT_ID", "").strip() or None
    )
    gcp_location = os.getenv("GCP_LOCATION", "global").strip() or "global"
    try:
        run_record = execute_trap_workflow(
            card_ids=payload.card_ids,
            cards_catalog=cards,
            prompts_catalog=prompts,
            scan_channel=payload.scan_channel,
            custom_trigger=payload.custom_trigger.strip(),
            gcp_project_id=gcp_project,
            gcp_location=gcp_location,
            hitl_approved=payload.hitl_approved,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    _store_run(run_record)
    return run_record


@router.post("/approve")
async def approve_trap_endpoint(
    request: Request, payload: TrapApproveRequest
) -> Dict[str, Any]:
    """Approve a TRAP run across the Stage 6 Human-In-The-Loop Gate."""
    _enforce_rate_limit(request)
    for idx, existing in enumerate(_TRAP_RUNS):
        if existing.get("run_id") == payload.run_id:
            updated = approve_trap_run(
                existing, approver=payload.approver, notes=payload.notes
            )
            _TRAP_RUNS[idx] = updated
            return updated
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"TRAP run '{payload.run_id}' not found in active history.",
    )
