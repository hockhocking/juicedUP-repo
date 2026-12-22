"""Stytch Session JWT & Connected Apps RBAC verifier for ejesse.com & Maypo.

Binds Stytch identities and scopes to the 4 canonical Governance Gates:
  - STRICT_CANON_LOCK -> stytch:ga01:canon_lock + MFA verified
  - TIER_1_HITL       -> stytch:hitl:tier1_approve
  - TIER_2_POLICY_BOUND -> stytch:policy:tier2_execute
  - TIER_3_AUTONOMOUS -> stytch:edge:tier3_read (read-only edge allowed)
"""

from __future__ import annotations

import base64
import json
import os
from typing import Any, Dict, List, Optional
import urllib.error
import urllib.request

GATE_REQUIRED_SCOPES: Dict[str, List[str]] = {
    "STRICT_CANON_LOCK": ["stytch:ga01:canon_lock", "stytch:hitl:tier1_approve"],
    "TIER_1_HITL": ["stytch:hitl:tier1_approve"],
    "TIER_2_POLICY_BOUND": ["stytch:policy:tier2_execute"],
    "TIER_3_AUTONOMOUS": [],
}

COUNCIL_ROLE_SCOPES: Dict[str, List[str]] = {
    "ga01_governor": [
        "stytch:ga01:canon_lock",
        "stytch:hitl:tier1_approve",
        "stytch:policy:tier2_execute",
        "stytch:edge:tier3_read",
    ],
    "aa01_analytics": [
        "stytch:policy:tier2_execute",
        "stytch:edge:tier3_read",
    ],
    "ba01_builder": [
        "stytch:policy:tier2_execute",
        "stytch:edge:tier3_read",
    ],
    "hitl_operator": [
        "stytch:hitl:tier1_approve",
        "stytch:policy:tier2_execute",
        "stytch:edge:tier3_read",
    ],
}

# Deterministic dev/test tokens allowed ONLY when STYTCH_DEV_FALLBACK=true and ENVIRONMENT != production
_DEV_TEST_TOKENS: Dict[str, Dict[str, Any]] = {
    "stytch_test_ga01_token": {
        "user_id": "user-test-ga01-governor",
        "email": "hustlehack@www.ejesse.com",
        "role": "ga01_governor",
        "council_agent": "GA-01",
        "mfa_verified": True,
        "scopes": COUNCIL_ROLE_SCOPES["ga01_governor"],
    },
    "stytch_test_operator_token": {
        "user_id": "user-test-hitl-operator",
        "email": "jesse@ejesse.com",
        "role": "hitl_operator",
        "council_agent": "GA-01",
        "mfa_verified": True,
        "scopes": COUNCIL_ROLE_SCOPES["hitl_operator"],
    },
    "stytch_test_aa01_token": {
        "user_id": "user-test-aa01-analytics",
        "email": "analytics@ejesse.com",
        "role": "aa01_analytics",
        "council_agent": "AA-01",
        "mfa_verified": False,
        "scopes": COUNCIL_ROLE_SCOPES["aa01_analytics"],
    },
    "stytch_test_ba01_token": {
        "user_id": "user-test-ba01-builder",
        "email": "builder@ejesse.com",
        "role": "ba01_builder",
        "council_agent": "BA-01",
        "mfa_verified": False,
        "scopes": COUNCIL_ROLE_SCOPES["ba01_builder"],
    },
}


def _is_production() -> bool:
    return os.getenv("ENVIRONMENT", "development").strip().lower() == "production"


def _dev_fallback_enabled() -> bool:
    if _is_production():
        return False
    raw = os.getenv("STYTCH_DEV_FALLBACK", "true").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def get_stytch_status() -> Dict[str, Any]:
    project_id = os.getenv("STYTCH_PROJECT_ID", "").strip()
    secret = os.getenv("STYTCH_SECRET", "").strip()
    public_token = os.getenv("STYTCH_PUBLIC_TOKEN", "").strip()
    stytch_env = os.getenv("STYTCH_ENV", "test").strip().lower()
    live_configured = bool(project_id and secret)

    if live_configured:
        mode = "live_api"
    elif _dev_fallback_enabled():
        mode = "dev_fallback"
    else:
        mode = "unconfigured_fail_closed"

    return {
        "provider": "stytch",
        "mode": mode,
        "stytch_env": "live" if stytch_env == "live" else "test",
        "live_credentials_configured": live_configured,
        "public_token_configured": bool(public_token),
        "dev_fallback_enabled": _dev_fallback_enabled(),
        "mutex_timeout_ms": 30000,
        "governance_gates": GATE_REQUIRED_SCOPES,
        "council_precedence": ["GA-01", "AA-01", "BA-01"],
    }


def authenticate_stytch_session(
    session_token: Optional[str] = None,
    session_jwt: Optional[str] = None,
    session_duration_minutes: int = 60,
) -> Dict[str, Any]:
    """Authenticate a Stytch session via Stytch REST API or non-prod dev fallback."""
    token = (session_token or "").strip()
    jwt_tok = (session_jwt or "").strip()

    if not token and not jwt_tok:
        return {
            "authenticated": False,
            "error": "Missing Stytch session_token or session_jwt",
            "scopes": [],
            "authorized_gates": ["TIER_3_AUTONOMOUS"],
        }

    project_id = os.getenv("STYTCH_PROJECT_ID", "").strip()
    secret = os.getenv("STYTCH_SECRET", "").strip()
    stytch_env = os.getenv("STYTCH_ENV", "test").strip().lower()

    if project_id and secret:
        base_url = (
            "https://api.stytch.com"
            if stytch_env == "live" or project_id.startswith("project-live-")
            else "https://test.stytch.com"
        )
        basic = base64.b64encode(f"{project_id}:{secret}".encode("utf-8")).decode("ascii")
        body: Dict[str, Any] = {"session_duration_minutes": session_duration_minutes}
        if token:
            body["session_token"] = token
        if jwt_tok:
            body["session_jwt"] = jwt_tok

        req = urllib.request.Request(
            f"{base_url}/v1/sessions/authenticate",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Basic {basic}",
                "Content-Type": "application/json",
                "User-Agent": "ejesse-maypo-stytch/2026.16.4",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return {
                "authenticated": False,
                "error": f"Stytch verification rejected (HTTP {exc.code})",
                "scopes": [],
                "authorized_gates": ["TIER_3_AUTONOMOUS"],
            }
        except Exception:
            return {
                "authenticated": False,
                "error": "Stytch upstream session verification unavailable",
                "scopes": [],
                "authorized_gates": ["TIER_3_AUTONOMOUS"],
            }

        session_obj = data.get("session") or {}
        user_obj = data.get("user") or {}
        roles = session_obj.get("roles") or user_obj.get("roles") or ["hitl_operator"]
        factors = session_obj.get("authentication_factors") or []
        mfa_verified = len(factors) >= 2 or bool(
            (session_obj.get("custom_claims") or {}).get("mfa_verified")
        )
        scopes: List[str] = []
        for r in roles:
            for sc in COUNCIL_ROLE_SCOPES.get(str(r), COUNCIL_ROLE_SCOPES["hitl_operator"]):
                if sc not in scopes:
                    scopes.append(sc)
        emails = user_obj.get("emails") or []
        primary_email = emails[0].get("email", "") if emails else ""
        return {
            "authenticated": True,
            "mode": "live_api",
            "user_id": user_obj.get("user_id", session_obj.get("user_id", "")),
            "email": primary_email,
            "roles": roles,
            "mfa_verified": mfa_verified,
            "scopes": scopes,
            "authorized_gates": _compute_authorized_gates(scopes, mfa_verified),
        }

    if _dev_fallback_enabled():
        lookup_key = token or jwt_tok
        profile = _DEV_TEST_TOKENS.get(lookup_key)
        if not profile:
            return {
                "authenticated": False,
                "mode": "dev_fallback",
                "error": "Unrecognized Stytch dev session token",
                "scopes": [],
                "authorized_gates": ["TIER_3_AUTONOMOUS"],
            }
        scopes = list(profile["scopes"])
        mfa = bool(profile["mfa_verified"])
        return {
            "authenticated": True,
            "mode": "dev_fallback",
            "user_id": profile["user_id"],
            "email": profile["email"],
            "roles": [profile["role"]],
            "council_agent": profile["council_agent"],
            "mfa_verified": mfa,
            "scopes": scopes,
            "authorized_gates": _compute_authorized_gates(scopes, mfa),
        }

    return {
        "authenticated": False,
        "mode": "unconfigured_fail_closed",
        "error": "Stytch credentials not configured in production environment",
        "scopes": [],
        "authorized_gates": ["TIER_3_AUTONOMOUS"],
    }


def _compute_authorized_gates(scopes: List[str], mfa_verified: bool) -> List[str]:
    scope_set = set(scopes)
    authorized: List[str] = []
    for gate, req_scopes in GATE_REQUIRED_SCOPES.items():
        if gate == "STRICT_CANON_LOCK" and not mfa_verified:
            continue
        if set(req_scopes) <= scope_set:
            authorized.append(gate)
    return authorized


def evaluate_hitl_gate(
    gate: str,
    operation: str,
    session_token: Optional[str] = None,
    session_jwt: Optional[str] = None,
) -> Dict[str, Any]:
    normalized_gate = gate.strip().upper()
    if normalized_gate not in GATE_REQUIRED_SCOPES:
        return {
            "decision": "DENY",
            "reason": f"Unknown governance gate: {gate}",
            "operation": operation,
            "mutex_timeout_ms": 30000,
        }
    if normalized_gate == "TIER_3_AUTONOMOUS":
        return {
            "decision": "ALLOW",
            "governance_gate": normalized_gate,
            "operation": operation,
            "council_owner": "AA-01",
            "mutex_timeout_ms": 30000,
        }

    session = authenticate_stytch_session(session_token=session_token, session_jwt=session_jwt)
    if not session.get("authenticated"):
        return {
            "decision": "STEP_UP_REQUIRED",
            "governance_gate": normalized_gate,
            "operation": operation,
            "required_stytch_scopes": GATE_REQUIRED_SCOPES[normalized_gate],
            "council_owner": "GA-01",
            "reason": session.get("error", "Stytch authentication required"),
            "mutex_timeout_ms": 30000,
        }

    if normalized_gate not in session.get("authorized_gates", []):
        return {
            "decision": "DENY",
            "governance_gate": normalized_gate,
            "operation": operation,
            "required_stytch_scopes": GATE_REQUIRED_SCOPES[normalized_gate],
            "granted_scopes": session.get("scopes", []),
            "council_owner": "GA-01",
            "reason": f"Session lacks required scope or MFA for {normalized_gate}",
            "mutex_timeout_ms": 30000,
        }

    return {
        "decision": "ALLOW",
        "governance_gate": normalized_gate,
        "operation": operation,
        "verified_user_id": session.get("user_id", ""),
        "granted_scopes": session.get("scopes", []),
        "council_owner": "GA-01",
        "mutex_timeout_ms": 30000,
    }
