"""FastMCP API route for the AI Periodic Table (03.GENAI / BIB-710.PT72)."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

try:
    from backend.data.periodic_table_ai import (
        CATALOG_METADATA,
        COMPLEXITY_ROWS,
        FUNCTIONAL_FAMILIES,
        PERIODIC_TABLE_ELEMENTS,
        compute_catalog_sha256,
        evaluate_staged_stack,
    )
except ImportError:
    from data.periodic_table_ai import (
        CATALOG_METADATA,
        COMPLEXITY_ROWS,
        FUNCTIONAL_FAMILIES,
        PERIODIC_TABLE_ELEMENTS,
        compute_catalog_sha256,
        evaluate_staged_stack,
    )

router = APIRouter(
    prefix="/api/v1/mcp",
    tags=["mcp", "periodic-table-ai"],
)


class PeriodicTableDispatchRequest(BaseModel):
    """Payload for validating and dispatching a staged AI Periodic Table stack to FastMCP."""

    elements: List[str] = Field(
        ...,
        min_length=1,
        max_length=17,
        description="List of AI Periodic Table element symbols (e.g. ['PR', 'RG', 'GR']).",
    )
    hh050_cleared: bool = Field(
        default=False,
        description="Whether the HH050 governance gate is cleared for f-Block elements.",
    )
    intent: str = Field(
        default="compile-skill-stack-plan",
        min_length=1,
        max_length=240,
        description="High-level architectural intent for the staged stack.",
    )
    target_ecosystem: str = Field(
        default="ejesse.com",
        min_length=1,
        max_length=64,
        description="Target ecosystem for FastMCP execution.",
    )


def _sign_payload(raw_bytes: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), raw_bytes, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def _post_upstream(
    url: str, body_bytes: bytes, signature: Optional[str]
) -> Dict[str, Any]:
    parsed_url = urllib.parse.urlparse(url)
    if parsed_url.scheme not in {"https", "http"} or not parsed_url.netloc:
        return {
            "ok": False,
            "http_status": 400,
            "error": "MAYPO_FASTMCP_URL must use http:// or https:// with a valid host",
        }

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "ejesse-periodic-table-ai/2026.4.0",
        "X-MPL-Call-Number": CATALOG_METADATA["call_number"],
    }
    if signature:
        headers["X-MPL-Signature-256"] = signature

    req = urllib.request.Request(url, data=body_bytes, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:  # nosec B310
            raw_resp = resp.read().decode("utf-8", errors="replace")
            try:
                parsed: Any = json.loads(raw_resp) if raw_resp else {}
            except json.JSONDecodeError:
                parsed = {"raw": raw_resp[:1024]}
            return {
                "ok": 200 <= resp.status < 300,
                "http_status": resp.status,
                "body": parsed,
            }
    except urllib.error.HTTPError as exc:
        err_text = exc.read().decode("utf-8", errors="replace")[:512]
        return {
            "ok": False,
            "http_status": exc.code,
            "error": err_text or str(exc),
        }
    except urllib.error.URLError as exc:
        return {
            "ok": False,
            "http_status": 502,
            "error": str(exc.reason),
        }


@router.get("/periodic-table-ai")
async def get_periodic_table_ai_catalog() -> Dict[str, Any]:
    """Return the canonical 17-element AI Periodic Table catalog and FastMCP wiring state."""
    upstream_url = os.getenv("MAYPO_FASTMCP_URL", "").strip()
    hmac_secret = os.getenv("MPL_WEBHOOK_HMAC_SECRET", "").strip()
    return {
        "metadata": CATALOG_METADATA,
        "catalog_sha256": compute_catalog_sha256(),
        "rows": COMPLEXITY_ROWS,
        "families": FUNCTIONAL_FAMILIES,
        "elements": PERIODIC_TABLE_ELEMENTS,
        "fastmcp": {
            "upstream_configured": bool(upstream_url),
            "hmac_configured": bool(hmac_secret),
            "mode": "live_upstream" if upstream_url else "dry_run",
        },
    }


@router.post("/periodic-table-ai")
async def dispatch_periodic_table_ai_mcp(payload: PeriodicTableDispatchRequest):
    """Validate HH050 f-Block gates, run diagnostics, and dispatch to FastMCP (or DRY_RUN_VALIDATED)."""
    evaluation = evaluate_staged_stack(
        symbols=payload.elements,
        hh050_cleared=payload.hh050_cleared,
    )

    if evaluation["unknown_symbols"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "status": "INVALID_ELEMENTS",
                "unknown_symbols": evaluation["unknown_symbols"],
                "message": (
                    "Unknown AI Periodic Table element symbol(s): "
                    + ", ".join(evaluation["unknown_symbols"])
                ),
            },
        )

    if not evaluation["staged_symbols"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "status": "EMPTY_STACK",
                "message": "Stage at least one AI Periodic Table element before dispatching.",
            },
        )

    if evaluation["blocked"]:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "status": "HH050_GATE_LOCKED",
                "call_number": CATALOG_METADATA["call_number"],
                "hh050_cleared": False,
                "blocked_elements": evaluation["f_block_symbols"],
                "message": (
                    "f-Block elements require HH050 clearance before FastMCP dispatch. "
                    "Clear the HH050 governance gate and retry."
                ),
                "diagnostics": evaluation,
            },
        )

    timestamp = datetime.now(timezone.utc).isoformat()
    envelope = {
        "call_number": CATALOG_METADATA["call_number"],
        "blueprint_id": CATALOG_METADATA["blueprint_id"],
        "intent": payload.intent.strip(),
        "target_ecosystem": payload.target_ecosystem.strip(),
        "hh050_cleared": payload.hh050_cleared,
        "elements": evaluation["staged_symbols"],
        "deployment_tier": evaluation["deployment_tier"],
        "skill_stack_plan": evaluation["skill_stack_plan"],
        "dispatched_at": timestamp,
    }
    raw_bytes = json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )
    payload_sha256 = hashlib.sha256(raw_bytes).hexdigest()

    upstream_url = os.getenv("MAYPO_FASTMCP_URL", "").strip()
    hmac_secret = os.getenv("MPL_WEBHOOK_HMAC_SECRET", "").strip()
    signature = _sign_payload(raw_bytes, hmac_secret) if hmac_secret else None

    if not upstream_url:
        return {
            "status": "DRY_RUN_VALIDATED",
            "mode": "dry_run",
            "call_number": CATALOG_METADATA["call_number"],
            "upstream_configured": False,
            "hmac_signed": bool(signature),
            "payload_sha256": payload_sha256,
            "dispatched_at": timestamp,
            "message": (
                "FastMCP payload validated in dry-run mode. Set MAYPO_FASTMCP_URL and "
                "MPL_WEBHOOK_HMAC_SECRET in Vercel to enable live upstream dispatch."
            ),
            "diagnostics": evaluation,
            "envelope": envelope,
        }

    upstream_result = await asyncio.to_thread(
        _post_upstream, upstream_url, raw_bytes, signature
    )
    if not upstream_result["ok"]:
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content={
                "status": "UPSTREAM_DISPATCH_FAILED",
                "mode": "live_upstream",
                "call_number": CATALOG_METADATA["call_number"],
                "upstream_configured": True,
                "hmac_signed": bool(signature),
                "payload_sha256": payload_sha256,
                "upstream_http_status": upstream_result["http_status"],
                "error": upstream_result.get("error", "Upstream FastMCP error"),
                "diagnostics": evaluation,
            },
        )

    return {
        "status": "UPSTREAM_DISPATCHED",
        "mode": "live_upstream",
        "call_number": CATALOG_METADATA["call_number"],
        "upstream_configured": True,
        "hmac_signed": bool(signature),
        "payload_sha256": payload_sha256,
        "dispatched_at": timestamp,
        "upstream_http_status": upstream_result["http_status"],
        "upstream_response": upstream_result.get("body", {}),
        "diagnostics": evaluation,
    }
