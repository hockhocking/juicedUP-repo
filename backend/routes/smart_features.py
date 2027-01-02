"""Google Workspace Smart Features & Privacy Controls REST API (/api/v1/smart-features).

Provides:
  - GET  /api/v1/smart-features/policy   : Canonical 3-setting matrix, regional defaults, legal bases & SHA-256
  - GET  /api/v1/smart-features/profile  : Effective smart-feature state & capability permissions for a profile/region
  - POST /api/v1/smart-features/profile  : Independently toggle any of the 3 controls or revoke all consent
  - POST /api/v1/smart-features/evaluate : Preflight capability check with remediation paths
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

try:
    from backend.data.smart_features import (
        CAPABILITY_MATRIX,
        DEFAULT_OFF_REGIONS,
        EEA_COUNTRY_CODES,
        LEGAL_BASES_MODEL,
        SMART_FEATURE_SETTINGS_CATALOG,
        AccountType,
        compute_smart_features_policy_sha256,
        evaluate_all_capabilities,
        evaluate_capability,
        normalize_region,
        resolve_regional_defaults,
    )
except ImportError:
    from data.smart_features import (
        CAPABILITY_MATRIX,
        DEFAULT_OFF_REGIONS,
        EEA_COUNTRY_CODES,
        LEGAL_BASES_MODEL,
        SMART_FEATURE_SETTINGS_CATALOG,
        AccountType,
        compute_smart_features_policy_sha256,
        evaluate_all_capabilities,
        evaluate_capability,
        normalize_region,
        resolve_regional_defaults,
    )

router = APIRouter(prefix="/api/v1/smart-features", tags=["smart-features", "privacy"])

MAX_PROFILES = 256
MAX_AUDIT_EVENTS = 32
_PROFILE_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")

_PROFILES: Dict[str, Dict[str, Any]] = {}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def reset_smart_feature_profiles() -> None:
    """Clear in-memory smart-feature profiles (used by automated tests)."""
    _PROFILES.clear()


def _validate_profile_id(profile_id: str) -> str:
    cleaned = (profile_id or "default").strip()
    if not _PROFILE_ID_RE.match(cleaned):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="profile_id must match ^[A-Za-z0-9._-]{1,64}$.",
        )
    return cleaned


def _evict_if_full() -> None:
    while len(_PROFILES) >= MAX_PROFILES:
        oldest_key = next(iter(_PROFILES))
        _PROFILES.pop(oldest_key, None)


def _get_or_init_profile(
    profile_id: str,
    region: Optional[str] = None,
    account_type: Optional[AccountType] = None,
) -> Dict[str, Any]:
    pid = _validate_profile_id(profile_id)
    existing = _PROFILES.get(pid)
    if existing is not None and region is None and account_type is None:
        return existing

    if existing is None:
        defaults = resolve_regional_defaults(
            region=region or "US",
            account_type=account_type or "personal",
        )
        _evict_if_full()
        record: Dict[str, Any] = {
            "profile_id": pid,
            "region": defaults["region"],
            "account_type": defaults["account_type"],
            "settings": dict(defaults["settings"]),
            "additional_controls": dict(defaults["additional_controls"]),
            "updated_at": _utc_now_iso(),
            "audit_log": [
                {
                    "event": "initialized_regional_defaults",
                    "timestamp": _utc_now_iso(),
                    "region": defaults["region"],
                    "opt_in_required_by_default": defaults[
                        "opt_in_required_by_default"
                    ],
                }
            ],
        }
        _PROFILES[pid] = record
        return record

    # Non-mutating regional/account preview when query params override an existing profile
    preview_region = normalize_region(region) if region else existing["region"]
    preview_account = account_type or existing["account_type"]
    if (
        preview_region != existing["region"]
        or preview_account != existing["account_type"]
    ):
        defaults = resolve_regional_defaults(
            region=preview_region, account_type=preview_account
        )
        return {
            "profile_id": pid,
            "region": defaults["region"],
            "account_type": defaults["account_type"],
            "settings": dict(defaults["settings"]),
            "additional_controls": dict(defaults["additional_controls"]),
            "updated_at": existing["updated_at"],
            "audit_log": list(existing["audit_log"]),
        }
    return existing


def _build_profile_response(record: Dict[str, Any]) -> Dict[str, Any]:
    defaults = resolve_regional_defaults(
        region=record["region"], account_type=record["account_type"]
    )
    capabilities, summary = evaluate_all_capabilities(
        settings=record["settings"],
        region=record["region"],
        account_type=record["account_type"],
        web_and_app_activity=record["additional_controls"]["web_and_app_activity"],
        dma_linked_services=record["additional_controls"]["dma_linked_services"],
    )
    return {
        "profile_id": record["profile_id"],
        "region": record["region"],
        "account_type": record["account_type"],
        "opt_in_required_by_default": defaults["opt_in_required_by_default"],
        "legal_basis_disclosure_required": defaults["legal_basis_disclosure_required"],
        "dma_controls_applicable": defaults["dma_controls_applicable"],
        "privacy_notice": defaults["privacy_notice"],
        "settings": dict(record["settings"]),
        "additional_controls": dict(record["additional_controls"]),
        "capability_summary": summary,
        "capabilities": capabilities,
        "updated_at": record["updated_at"],
        "audit_log": list(record["audit_log"]),
        "policy_sha256": compute_smart_features_policy_sha256(),
    }


class SmartFeaturesUpdateRequest(BaseModel):
    """Granular independent update payload for the 3 smart-feature controls."""

    profile_id: str = Field(default="default", min_length=1, max_length=64)
    region: Optional[str] = Field(default=None, min_length=2, max_length=8)
    account_type: Optional[AccountType] = None
    gmail_chat_meet: Optional[bool] = None
    google_workspace: Optional[bool] = None
    other_google_products: Optional[bool] = None
    web_and_app_activity: Optional[bool] = None
    dma_linked_services: Optional[bool] = None
    revoke_all: bool = False
    reset_to_regional_defaults: bool = False


class CapabilityEvaluateRequest(BaseModel):
    """Preflight evaluation request for a juicedUP / Workspace smart capability."""

    capability: str = Field(..., min_length=2, max_length=80)
    profile_id: str = Field(default="default", min_length=1, max_length=64)
    region: Optional[str] = Field(default=None, min_length=2, max_length=8)
    account_type: Optional[AccountType] = None
    settings_override: Optional[Dict[str, bool]] = None
    web_and_app_activity: Optional[bool] = None
    dma_linked_services: Optional[bool] = None


def _append_audit(record: Dict[str, Any], entry: Dict[str, Any]) -> None:
    log: List[Dict[str, Any]] = record.setdefault("audit_log", [])
    log.append(entry)
    while len(log) > MAX_AUDIT_EVENTS:
        log.pop(0)


@router.get("/policy")
async def get_smart_features_policy() -> Dict[str, Any]:
    """Return the canonical 3-setting Google Workspace smart-features governance matrix."""
    return {
        "schema_version": 1,
        "policy_sha256": compute_smart_features_policy_sha256(),
        "settings_catalog": SMART_FEATURE_SETTINGS_CATALOG,
        "capabilities": CAPABILITY_MATRIX,
        "default_off_regions": sorted(DEFAULT_OFF_REGIONS),
        "eea_country_codes": sorted(EEA_COUNTRY_CODES),
        "legal_bases": LEGAL_BASES_MODEL,
    }


@router.get("/profile")
async def get_smart_features_profile(
    profile_id: str = Query(default="default", max_length=64),
    region: Optional[str] = Query(default=None, max_length=8),
    account_type: Optional[Literal["personal", "work_or_school"]] = Query(default=None),
) -> Dict[str, Any]:
    """Resolve effective smart-feature settings and capability gates for a profile."""
    record = _get_or_init_profile(
        profile_id=profile_id,
        region=region,
        account_type=account_type,
    )
    return _build_profile_response(record)


def _apply_profile_updates(
    record: Dict[str, Any], payload: SmartFeaturesUpdateRequest
) -> tuple[str, Dict[str, bool]]:
    changed_fields: Dict[str, bool] = {}
    if payload.reset_to_regional_defaults:
        defaults = resolve_regional_defaults(
            region=record["region"], account_type=record["account_type"]
        )
        record["settings"] = dict(defaults["settings"])
        record["additional_controls"] = dict(defaults["additional_controls"])
        return "reset_to_regional_defaults", changed_fields

    if payload.revoke_all:
        for key in ("gmail_chat_meet", "google_workspace", "other_google_products"):
            record["settings"][key] = False
            changed_fields[key] = False
        record["additional_controls"]["dma_linked_services"] = False
        return "consent_revoked_all", changed_fields

    for key in ("gmail_chat_meet", "google_workspace", "other_google_products"):
        val = getattr(payload, key)
        if val is not None:
            record["settings"][key] = bool(val)
            changed_fields[key] = bool(val)
    for ctrl in ("web_and_app_activity", "dma_linked_services"):
        val = getattr(payload, ctrl)
        if val is not None:
            record["additional_controls"][ctrl] = bool(val)
            changed_fields[ctrl] = bool(val)
    return "settings_updated", changed_fields


@router.post("/profile")
async def update_smart_features_profile(
    payload: SmartFeaturesUpdateRequest,
) -> Dict[str, Any]:
    """Independently update any of the 3 smart-feature settings or revoke consent."""
    pid = _validate_profile_id(payload.profile_id)
    record = _PROFILES.get(pid)
    if record is None:
        record = _get_or_init_profile(
            profile_id=pid,
            region=payload.region or "US",
            account_type=payload.account_type or "personal",
        )

    if payload.region is not None:
        record["region"] = normalize_region(payload.region)
    if payload.account_type is not None:
        record["account_type"] = payload.account_type

    event_name, changed_fields = _apply_profile_updates(record, payload)
    ts = _utc_now_iso()
    record["updated_at"] = ts
    opt_out = payload.revoke_all or any(v is False for v in changed_fields.values())
    _append_audit(
        record,
        {
            "event": event_name,
            "timestamp": ts,
            "region": record["region"],
            "account_type": record["account_type"],
            "changes": changed_fields,
            "lifecycle_effect": (
                LEGAL_BASES_MODEL["data_lifecycle"]["on_opt_out_or_delete"]
                if opt_out
                else LEGAL_BASES_MODEL["data_lifecycle"]["active_use"]
            ),
        },
    )
    return _build_profile_response(record)


@router.post("/evaluate")
async def evaluate_smart_feature_capability(
    payload: CapabilityEvaluateRequest,
) -> Dict[str, Any]:
    """Run a deterministic preflight check for a juicedUP / Workspace smart capability."""
    record = _get_or_init_profile(
        profile_id=payload.profile_id,
        region=payload.region,
        account_type=payload.account_type,
    )
    effective_settings = dict(record["settings"])
    if payload.settings_override:
        for k, v in payload.settings_override.items():
            if k in SMART_FEATURE_SETTINGS_CATALOG:
                effective_settings[k] = bool(v)

    waa = (
        payload.web_and_app_activity
        if payload.web_and_app_activity is not None
        else record["additional_controls"]["web_and_app_activity"]
    )
    dma = (
        payload.dma_linked_services
        if payload.dma_linked_services is not None
        else record["additional_controls"]["dma_linked_services"]
    )

    result = evaluate_capability(
        payload.capability,
        settings=effective_settings,
        region=payload.region or record["region"],
        account_type=payload.account_type or record["account_type"],
        web_and_app_activity=waa,
        dma_linked_services=dma,
    )
    if not result["known"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["blocking_reason"],
        )
    return result
