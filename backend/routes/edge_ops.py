"""FastAPI routes for inspecting and applying Split-Domain IONOS DNS & Vercel Edge Ops."""

from __future__ import annotations

import os
from typing import Optional

from fastapi import APIRouter, Header, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

try:
    from backend.auth.stytch_client import evaluate_hitl_gate
    from backend.edge_ops.juicedup_edge_controller import (
        IonosClient,
        VercelClient,
        plan_split_domain_dns_repair,
    )
except ImportError:
    from auth.stytch_client import evaluate_hitl_gate
    from edge_ops.juicedup_edge_controller import (
        IonosClient,
        VercelClient,
        plan_split_domain_dns_repair,
    )

router = APIRouter(prefix="/api/edge", tags=["edge-ops"])

# Baseline snapshot captured from live dig on ejesse.com & www.ejesse.com
_LIVE_SNAPSHOT_BASELINE = [
    {"name": "ejesse.com", "type": "A", "content": "76.76.21.21"},
    {"name": "ejesse.com", "type": "MX", "content": "aspmx.l.google.com", "prio": 1},
    {"name": "ejesse.com", "type": "MX", "content": "alt1.aspmx.l.google.com", "prio": 5},
    {"name": "ejesse.com", "type": "MX", "content": "alt2.aspmx.l.google.com", "prio": 5},
    {"name": "ejesse.com", "type": "MX", "content": "alt3.aspmx.l.google.com", "prio": 10},
    {"name": "ejesse.com", "type": "MX", "content": "alt4.aspmx.l.google.com", "prio": 10},
    {
        "name": "ejesse.com",
        "type": "TXT",
        "content": "v=spf1 include:_spf.google.com include:_spf-us.ionos.com ~all",
    },
    {
        "name": "ejesse.com",
        "type": "TXT",
        "content": "google-site-verification=wS6nBny1-3TPSsCGwwnKkAU6fKY6-Nyun2a9V-Zqu4E",
    },
    {
        "name": "ejesse.com",
        "type": "TXT",
        "content": "google-site-verification=pDfYEX_VJ4y3rlcukjlnnqWcDt0qRPhIx_woUdwOOnw",
    },
    {"name": "www.ejesse.com", "type": "A", "content": "76.76.21.21"},
    {"name": "www.ejesse.com", "type": "MX", "content": "smtp.google.com", "prio": 1},
]


class ApplyDnsRequest(BaseModel):
    dry_run: bool = True
    session_token: Optional[str] = None
    session_jwt: Optional[str] = None


@router.get("/dns-plan")
async def preview_split_domain_dns_plan():
    """Return the deterministic split-domain DNS repair plan and provider readiness."""
    ionos = IonosClient()
    vercel = VercelClient()
    plan = plan_split_domain_dns_repair(_LIVE_SNAPSHOT_BASELINE)
    return {
        "ionos_api_configured": ionos.configured,
        "vercel_api_configured": vercel.configured,
        "routes_ready": {
            "ejesse_root": "/",
            "maypo_portal": "/Maypo",
            "hustle_cards": "/cards",
            "ai_periodic_table": "/ai-elements",
            "ads_txt": "/ads.txt",
        },
        "dns_repair_plan": plan,
    }


@router.post("/apply-dns")
async def apply_split_domain_dns(
    payload: ApplyDnsRequest,
    x_api_key: Optional[str] = Header(default=None),
    authorization: Optional[str] = Header(default=None),
):
    """Apply split-domain IONOS DNS repair behind GA-01 Tier 1 HITL or SYNC_API_KEY."""
    sync_key = os.getenv("SYNC_API_KEY", "").strip()
    key_authorized = bool(sync_key and x_api_key and x_api_key.strip() == sync_key)

    bearer = None
    if authorization and authorization.lower().startswith("bearer "):
        bearer = authorization[7:].strip()

    if not key_authorized:
        verdict = evaluate_hitl_gate(
            gate="TIER_1_HITL",
            operation="POST /api/edge/apply-dns",
            session_token=payload.session_token or bearer,
            session_jwt=payload.session_jwt,
        )
        if verdict.get("decision") != "ALLOW":
            return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content=verdict)

    ionos = IonosClient()
    if not ionos.configured:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "applied": False,
                "reason": "IONOS_API_KEY is not configured in environment",
                "preview_plan": plan_split_domain_dns_repair(_LIVE_SNAPSHOT_BASELINE),
            },
        )

    result = ionos.apply_ejesse_split_mail_repair(dry_run=payload.dry_run)
    return result
