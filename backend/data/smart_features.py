"""Google Workspace Smart Features & Privacy Controls governance engine for juicedUP.

Encodes the three-tier independent smart feature control architecture:
1. `gmail_chat_meet`       — Smart features in Gmail, Chat, and Meet
2. `google_workspace`      — Smart features in Google Workspace (incl. Gemini)
3. `other_google_products` — Smart features in other Google products (Maps, Wallet)

Enforces:
- Regional privacy-by-default (OFF by default in EEA, UK, Switzerland, and Japan)
- Account-type scoping (Personal vs. Work/School for external product features)
- Additional DMA linked services & Web/App Activity preconditions
- Legal bases (revocable consent & legitimate interests with safeguards)
- Data lifecycle rules (immediate future-use halt on opt-out or deletion)
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, FrozenSet, List, Literal, Optional, Tuple

SettingKey = Literal["gmail_chat_meet", "google_workspace", "other_google_products"]
AccountType = Literal["personal", "work_or_school"]

# European Economic Area (30 states) + EU/EEA shorthand codes
EEA_COUNTRY_CODES: FrozenSet[str] = frozenset(
    {
        "AT",
        "BE",
        "BG",
        "HR",
        "CY",
        "CZ",
        "DK",
        "EE",
        "FI",
        "FR",
        "DE",
        "GR",
        "HU",
        "IS",
        "IE",
        "IT",
        "LV",
        "LI",
        "LT",
        "LU",
        "MT",
        "NL",
        "NO",
        "PL",
        "PT",
        "RO",
        "SK",
        "SI",
        "ES",
        "SE",
        "EEA",
        "EU",
    }
)

# Regions where smart features are OFF by default (explicit opt-in required)
DEFAULT_OFF_REGIONS: FrozenSet[str] = EEA_COUNTRY_CODES | frozenset(
    {"GB", "UK", "CH", "JP"}
)

# Regions where EEA/UK/Switzerland GDPR legal-basis disclosure applies
LEGAL_BASIS_DISCLOSURE_REGIONS: FrozenSet[str] = EEA_COUNTRY_CODES | frozenset(
    {"GB", "UK", "CH"}
)

SMART_FEATURE_SETTINGS_CATALOG: Dict[str, Dict[str, Any]] = {
    "gmail_chat_meet": {
        "id": "gmail_chat_meet",
        "name": "Smart features in Gmail, Chat, and Meet",
        "independent": True,
        "where_to_find": ["Gmail"],
        "web_browser_only_surfaces": [],
        "description": (
            "Controls use of your Gmail, Chat, and Meet data to provide smart "
            "features that personalize your experience in these products."
        ),
        "examples": [
            "Smart Compose in Gmail",
            "Summary cards in Gmail (order tracking, flight confirmations)",
        ],
        "surfaces": ["gmail", "chat", "meet"],
        "navigation_steps": {
            "gmail_web": (
                "Gmail -> Settings -> See all settings -> General -> Smart features -> "
                "Turn on smart features in Gmail, Chat, and Meet"
            ),
            "mobile_note": (
                "Changes apply across signed-in devices and apps; update the mobile "
                "Gmail app if notifications do not appear. Some desktop changes may "
                "not reflect in the mobile app."
            ),
        },
    },
    "google_workspace": {
        "id": "google_workspace",
        "name": "Smart features in Google Workspace",
        "independent": True,
        "where_to_find": ["Gmail", "Calendar", "Chat", "Drive", "Meet", "Voice"],
        "web_browser_only_surfaces": ["Calendar", "Chat", "Drive", "Meet", "Voice"],
        "description": (
            "Controls use of your Workspace data to provide smart features across "
            "Workspace products. Does not affect smart features that personalize "
            "your experience in Gmail, Chat, and Meet."
        ),
        "examples": [
            "Show events from Gmail in Calendar (flight itineraries and invitations)",
            "Google Workspace with Gemini (reference Drive files from Gmail)",
            "Personalized Workspace search (keyword and file suggestions)",
            "Record, transcribe, and summarize notes in Meet and Voice",
        ],
        "surfaces": [
            "gmail",
            "calendar",
            "chat",
            "drive",
            "meet",
            "voice",
            "gemini_workspace",
        ],
        "navigation_steps": {
            "gmail": "Gmail -> Settings -> See all settings -> General -> Google Workspace smart features -> Manage",
            "calendar": "Calendar -> Settings -> General -> Google Workspace smart features -> Manage",
            "chat": "Chat -> Settings -> Data Privacy -> Google Workspace smart features -> Manage settings",
            "drive": "Drive -> Settings -> Privacy -> Manage Workspace smart feature settings",
            "meet": "Meet -> Settings -> General -> Google Workspace smart features -> Manage",
        },
    },
    "other_google_products": {
        "id": "other_google_products",
        "name": "Smart features in other Google products",
        "independent": True,
        "where_to_find": ["Gmail", "Calendar", "Chat", "Drive", "Meet", "Voice"],
        "web_browser_only_surfaces": ["Calendar", "Chat", "Drive", "Meet", "Voice"],
        "description": (
            "Controls use of your Workspace data to provide smart features in other "
            "Google products outside Workspace. Subject to additional controls such "
            "as Web and App Activity and DMA linked services (in the EU)."
        ),
        "examples": [
            "Restaurant reservations and to-go orders in Maps (personal accounts only)",
            "Suggested tickets, passes, and loyalty cards in Wallet (personal accounts only)",
        ],
        "surfaces": ["maps", "wallet", "external_google_products"],
        "additional_controls": ["web_and_app_activity", "dma_linked_services_eu"],
        "personal_account_only_examples": True,
        "navigation_steps": {
            "gmail": "Gmail -> Settings -> See all settings -> General -> Google Workspace smart features -> Manage",
            "calendar": "Calendar -> Settings -> General -> Google Workspace smart features -> Manage",
            "chat": "Chat -> Settings -> Data Privacy -> Google Workspace smart features -> Manage settings",
            "drive": "Drive -> Settings -> Privacy -> Manage Workspace smart feature settings",
            "meet": "Meet -> Settings -> General -> Google Workspace smart features -> Manage",
        },
    },
}

CAPABILITY_MATRIX: Dict[str, Dict[str, Any]] = {
    "gmail_smart_compose": {
        "id": "gmail_smart_compose",
        "label": "Gmail Smart Compose & Reply Suggestions",
        "required_setting": "gmail_chat_meet",
        "surface": "gmail",
        "personal_only": False,
        "requires_dma_in_eu": False,
        "juicedup_module": "antigravity-workspace-mesh",
    },
    "gmail_summary_cards": {
        "id": "gmail_summary_cards",
        "label": "Gmail Order & Flight Summary Cards",
        "required_setting": "gmail_chat_meet",
        "surface": "gmail",
        "personal_only": False,
        "requires_dma_in_eu": False,
        "juicedup_module": "antigravity-workspace-mesh",
    },
    "gemini_drive_cross_reference": {
        "id": "gemini_drive_cross_reference",
        "label": "Gemini Cross-Surface Reference (Drive from Gmail)",
        "required_setting": "google_workspace",
        "surface": "gemini_workspace",
        "personal_only": False,
        "requires_dma_in_eu": False,
        "juicedup_module": "api.chat.stream",
    },
    "calendar_events_from_gmail": {
        "id": "calendar_events_from_gmail",
        "label": "Automatic Events from Gmail to Calendar",
        "required_setting": "google_workspace",
        "surface": "calendar",
        "personal_only": False,
        "requires_dma_in_eu": False,
        "juicedup_module": "antigravity-workspace-mesh",
    },
    "meet_voice_transcribe_summarize": {
        "id": "meet_voice_transcribe_summarize",
        "label": "Meet & Voice Note Recording, Transcription, and Summary",
        "required_setting": "google_workspace",
        "surface": "meet",
        "personal_only": False,
        "requires_dma_in_eu": False,
        "juicedup_module": "ecosystem_console",
    },
    "workspace_personalized_search": {
        "id": "workspace_personalized_search",
        "label": "Personalized Workspace Search & File Suggestions",
        "required_setting": "google_workspace",
        "surface": "drive",
        "personal_only": False,
        "requires_dma_in_eu": False,
        "juicedup_module": "antigravity-workspace-mesh",
    },
    "maps_reservations_orders": {
        "id": "maps_reservations_orders",
        "label": "Restaurant Reservations & To-Go Orders in Maps",
        "required_setting": "other_google_products",
        "surface": "maps",
        "personal_only": True,
        "requires_dma_in_eu": True,
        "juicedup_module": "external_google_products",
    },
    "wallet_tickets_loyalty_cards": {
        "id": "wallet_tickets_loyalty_cards",
        "label": "Suggested Tickets, Passes, and Loyalty Cards in Wallet",
        "required_setting": "other_google_products",
        "surface": "wallet",
        "personal_only": True,
        "requires_dma_in_eu": True,
        "juicedup_module": "external_google_products",
    },
}

LEGAL_BASES_MODEL: Dict[str, Any] = {
    "applies_to_regions": ["EEA", "UK", "Switzerland"],
    "privacy_notices": {
        "personal": "Google Privacy Policy & Smart Features Notice",
        "work_or_school": "Google Cloud Privacy Notice & Smart Features Notice",
    },
    "bases": [
        {
            "id": "consent",
            "title": "Your consent",
            "revocable_anytime": True,
            "purposes": [
                "Personalize smart features in Gmail, Chat, and Meet",
                "Personalize smart features across Google Workspace (independent of Gmail/Chat/Meet)",
                "Personalize smart features in other Google products outside Workspace",
            ],
        },
        {
            "id": "legitimate_interests",
            "title": "Google and third parties' legitimate interests (with privacy safeguards)",
            "requires_active_setting": True,
            "purposes": [
                "Providing, maintaining, and improving services for users",
                "Developing new products and features useful for customers and users",
                "Performing research that benefits users and the public",
            ],
        },
    ],
    "data_lifecycle": {
        "active_use": (
            "Workspace Content & Activity is used to provide smart features while the "
            "corresponding smart feature setting is turned ON."
        ),
        "on_opt_out_or_delete": (
            "Turning off a smart feature setting or deleting Workspace Content & Activity "
            "immediately stops that data from being used to provide relevant smart features "
            "and stops future use for feature improvement."
        ),
        "persisted_learnings": (
            "Aggregated learnings already developed from prior improvement processes may "
            "persist even after a smart feature setting is turned off."
        ),
    },
}


def normalize_region(region: Optional[str]) -> str:
    """Normalize a country/region code to uppercase ISO-like code."""
    cleaned = (region or "US").strip().upper()
    return cleaned if cleaned else "US"


def is_default_off_region(region: Optional[str]) -> bool:
    """Return True if smart features default to OFF in the given region (EEA, UK, CH, JP)."""
    return normalize_region(region) in DEFAULT_OFF_REGIONS


def is_eu_or_eea_region(region: Optional[str]) -> bool:
    """Return True if the region is subject to EU DMA linked-services controls."""
    return normalize_region(region) in EEA_COUNTRY_CODES


def resolve_regional_defaults(
    region: Optional[str] = "US",
    account_type: AccountType = "personal",
) -> Dict[str, Any]:
    """Compute default independent smart-feature flags for a region and account type."""
    norm_region = normalize_region(region)
    opt_in_required = norm_region in DEFAULT_OFF_REGIONS
    default_flag = not opt_in_required
    return {
        "region": norm_region,
        "account_type": account_type,
        "opt_in_required_by_default": opt_in_required,
        "legal_basis_disclosure_required": norm_region
        in LEGAL_BASIS_DISCLOSURE_REGIONS,
        "dma_controls_applicable": norm_region in EEA_COUNTRY_CODES,
        "privacy_notice": LEGAL_BASES_MODEL["privacy_notices"][account_type],
        "settings": {
            "gmail_chat_meet": default_flag,
            "google_workspace": default_flag,
            "other_google_products": default_flag,
        },
        "additional_controls": {
            "web_and_app_activity": default_flag,
            "dma_linked_services": False if norm_region in EEA_COUNTRY_CODES else True,
        },
    }


def evaluate_capability(
    capability_id: str,
    *,
    settings: Dict[str, bool],
    region: Optional[str] = "US",
    account_type: AccountType = "personal",
    web_and_app_activity: bool = True,
    dma_linked_services: bool = False,
) -> Dict[str, Any]:
    """Evaluate whether a specific smart-feature capability is permitted."""
    cap = CAPABILITY_MATRIX.get(capability_id)
    if cap is None:
        return {
            "capability": capability_id,
            "known": False,
            "allowed": False,
            "blocking_reason": f"Unknown capability '{capability_id}'.",
            "required_setting": None,
        }

    norm_region = normalize_region(region)
    req_setting = cap["required_setting"]
    setting_enabled = bool(settings.get(req_setting, False))
    reasons: List[str] = []

    if not setting_enabled:
        setting_name = SMART_FEATURE_SETTINGS_CATALOG[req_setting]["name"]
        reasons.append(
            f"Setting '{setting_name}' ({req_setting}) is OFF."
            + (
                f" In {norm_region}, smart features default to OFF and require explicit opt-in."
                if norm_region in DEFAULT_OFF_REGIONS
                else ""
            )
        )

    if cap["personal_only"] and account_type != "personal":
        reasons.append(
            f"'{cap['label']}' is available for personal Google Accounts only "
            f"(current account_type='{account_type}')."
        )

    if req_setting == "other_google_products":
        if not web_and_app_activity:
            reasons.append("Web and App Activity control is OFF.")
        if (
            cap["requires_dma_in_eu"]
            and norm_region in EEA_COUNTRY_CODES
            and not dma_linked_services
        ):
            reasons.append(
                "DMA linked services consent is required in the EU/EEA for cross-product personalization."
            )

    allowed = len(reasons) == 0
    return {
        "capability": capability_id,
        "label": cap["label"],
        "known": True,
        "allowed": allowed,
        "required_setting": req_setting,
        "surface": cap["surface"],
        "juicedup_module": cap["juicedup_module"],
        "region": norm_region,
        "account_type": account_type,
        "legal_basis": (
            "consent"
            if norm_region in LEGAL_BASIS_DISCLOSURE_REGIONS
            else "user_setting"
        ),
        "blocking_reasons": reasons,
        "remediation": (
            None
            if allowed
            else SMART_FEATURE_SETTINGS_CATALOG[req_setting]["navigation_steps"]
        ),
    }


def evaluate_all_capabilities(
    *,
    settings: Dict[str, bool],
    region: Optional[str] = "US",
    account_type: AccountType = "personal",
    web_and_app_activity: bool = True,
    dma_linked_services: bool = False,
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Evaluate all registered capabilities and return detailed list plus summary counts."""
    results = [
        evaluate_capability(
            cap_id,
            settings=settings,
            region=region,
            account_type=account_type,
            web_and_app_activity=web_and_app_activity,
            dma_linked_services=dma_linked_services,
        )
        for cap_id in CAPABILITY_MATRIX
    ]
    allowed_count = sum(1 for item in results if item["allowed"])
    summary = {
        "total": len(results),
        "allowed": allowed_count,
        "gated": len(results) - allowed_count,
    }
    return results, summary


def compute_smart_features_policy_sha256() -> str:
    """Compute a deterministic SHA-256 digest of the smart-features governance matrix."""
    payload = json.dumps(
        {
            "settings": SMART_FEATURE_SETTINGS_CATALOG,
            "capabilities": CAPABILITY_MATRIX,
            "default_off_regions": sorted(DEFAULT_OFF_REGIONS),
            "legal_bases": LEGAL_BASES_MODEL,
        },
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
