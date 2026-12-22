"""FastAPI routes for Stytch Session verification and GA-01 Tier 1 HITL authorization."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Header, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

try:
    from backend.auth.stytch_client import (
        authenticate_stytch_session,
        evaluate_hitl_gate,
        get_stytch_status,
    )
except ImportError:
    from auth.stytch_client import (
        authenticate_stytch_session,
        evaluate_hitl_gate,
        get_stytch_status,
    )

router = APIRouter(prefix="/api/v1/auth", tags=["stytch-auth"])


class SessionVerifyRequest(BaseModel):
    session_token: Optional[str] = Field(default=None, max_length=2048)
    session_jwt: Optional[str] = Field(default=None, max_length=4096)
    session_duration_minutes: int = Field(default=60, ge=5, le=1440)


class HitlAuthorizeRequest(BaseModel):
    operation: str = Field(..., min_length=1, max_length=240)
    governance_gate: str = Field(default="TIER_1_HITL", max_length=64)
    session_token: Optional[str] = Field(default=None, max_length=2048)
    session_jwt: Optional[str] = Field(default=None, max_length=4096)


@router.get("/status")
async def auth_status():
    """Return Stytch integration readiness, governance gates, and Council precedence."""
    return get_stytch_status()


@router.post("/verify")
async def verify_session(
    payload: SessionVerifyRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Verify a Stytch session token or bearer JWT."""
    bearer = None
    if authorization and authorization.lower().startswith("bearer "):
        bearer = authorization[7:].strip()
    result = authenticate_stytch_session(
        session_token=payload.session_token or bearer,
        session_jwt=payload.session_jwt,
        session_duration_minutes=payload.session_duration_minutes,
    )
    code = status.HTTP_200_OK if result.get("authenticated") else status.HTTP_401_UNAUTHORIZED
    return JSONResponse(status_code=code, content=result)


@router.post("/hitl-authorize")
async def hitl_authorize(
    payload: HitlAuthorizeRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Evaluate GA-01 Tier 1 HITL or STRICT_CANON_LOCK authorization for an operation."""
    bearer = None
    if authorization and authorization.lower().startswith("bearer "):
        bearer = authorization[7:].strip()
    verdict = evaluate_hitl_gate(
        gate=payload.governance_gate,
        operation=payload.operation,
        session_token=payload.session_token or bearer,
        session_jwt=payload.session_jwt,
    )
    decision = verdict.get("decision")
    if decision == "ALLOW":
        code = status.HTTP_200_OK
    elif decision == "STEP_UP_REQUIRED":
        code = status.HTTP_401_UNAUTHORIZED
    else:
        code = status.HTTP_403_FORBIDDEN
    return JSONResponse(status_code=code, content=verdict)
