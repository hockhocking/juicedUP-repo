"""Unit tests for Google Workspace 3-tier Smart Features & Privacy Controls."""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

repo_root = Path(__file__).resolve().parents[2]
backend_path = repo_root / "backend"
for path in (str(repo_root), str(backend_path)):
    if path not in sys.path:
        sys.path.insert(0, path)

from backend.agents.antigravity_guardian import (  # noqa: E402
    build_guardian_safety_policies,
    is_unconsented_workspace_smart_call,
)
from backend.app import app  # noqa: E402
from backend.routes.smart_features import reset_smart_feature_profiles  # noqa: E402

client = TestClient(app)


def test_smart_features_policy_catalog():
    res = client.get("/api/v1/smart-features/policy")
    assert res.status_code == 200
    body = res.json()
    assert set(body["settings_catalog"].keys()) == {
        "gmail_chat_meet",
        "google_workspace",
        "other_google_products",
    }
    assert len(body["policy_sha256"]) == 64
    for code in ("DE", "FR", "GB", "CH", "JP"):
        assert code in body["default_off_regions"]
    assert body["legal_bases"]["applies_to_regions"] == ["EEA", "UK", "Switzerland"]


def test_regional_defaults_off_in_eea_uk_ch_jp_and_on_in_us():
    reset_smart_feature_profiles()

    us_res = client.get("/api/v1/smart-features/profile?profile_id=us-user&region=US")
    assert us_res.status_code == 200
    us = us_res.json()
    assert us["opt_in_required_by_default"] is False
    assert us["settings"] == {
        "gmail_chat_meet": True,
        "google_workspace": True,
        "other_google_products": True,
    }
    assert us["capability_summary"]["allowed"] == us["capability_summary"]["total"]

    for region in ("DE", "GB", "CH", "JP"):
        res = client.get(
            f"/api/v1/smart-features/profile?profile_id=reg-{region}&region={region}"
        )
        assert res.status_code == 200
        data = res.json()
        assert data["opt_in_required_by_default"] is True
        assert data["settings"] == {
            "gmail_chat_meet": False,
            "google_workspace": False,
            "other_google_products": False,
        }
        assert data["capability_summary"]["allowed"] == 0


def test_independent_toggle_isolation_and_consent_revocation():
    reset_smart_feature_profiles()

    # Start in Germany (all OFF), turn ON only google_workspace
    upd = client.post(
        "/api/v1/smart-features/profile",
        json={
            "profile_id": "eu-indep",
            "region": "DE",
            "account_type": "personal",
            "google_workspace": True,
            "other_google_products": False,
            "gmail_chat_meet": False,
        },
    )
    assert upd.status_code == 200
    body = upd.json()
    assert body["settings"] == {
        "gmail_chat_meet": False,
        "google_workspace": True,
        "other_google_products": False,
    }

    # Cross-Workspace Gemini capability is allowed
    ev_ws = client.post(
        "/api/v1/smart-features/evaluate",
        json={"profile_id": "eu-indep", "capability": "gemini_drive_cross_reference"},
    )
    assert ev_ws.status_code == 200
    assert ev_ws.json()["allowed"] is True
    assert ev_ws.json()["legal_basis"] == "consent"

    # Gmail-local summary cards remain gated independently
    ev_gmail = client.post(
        "/api/v1/smart-features/evaluate",
        json={"profile_id": "eu-indep", "capability": "gmail_summary_cards"},
    )
    assert ev_gmail.status_code == 200
    assert ev_gmail.json()["allowed"] is False
    assert ev_gmail.json()["remediation"] is not None

    # Revoke all consent immediately disables all controls and logs lifecycle effect
    rev = client.post(
        "/api/v1/smart-features/profile",
        json={"profile_id": "eu-indep", "revoke_all": True},
    )
    assert rev.status_code == 200
    rev_body = rev.json()
    assert rev_body["settings"] == {
        "gmail_chat_meet": False,
        "google_workspace": False,
        "other_google_products": False,
    }
    assert rev_body["audit_log"][-1]["event"] == "consent_revoked_all"
    assert "immediately stops" in rev_body["audit_log"][-1]["lifecycle_effect"]


def test_personal_only_and_eu_dma_controls_for_other_google_products():
    reset_smart_feature_profiles()

    # Work/school account cannot use personal-only Maps reservations even if toggle is ON
    ev_work = client.post(
        "/api/v1/smart-features/evaluate",
        json={
            "profile_id": "work-us",
            "region": "US",
            "account_type": "work_or_school",
            "capability": "maps_reservations_orders",
        },
    )
    assert ev_work.status_code == 200
    assert ev_work.json()["allowed"] is False
    assert any(
        "personal Google Accounts only" in r for r in ev_work.json()["blocking_reasons"]
    )

    # EU personal account with other_google_products ON still needs DMA linked services
    ev_dma_missing = client.post(
        "/api/v1/smart-features/evaluate",
        json={
            "profile_id": "eu-dma",
            "region": "FR",
            "account_type": "personal",
            "capability": "wallet_tickets_loyalty_cards",
            "settings_override": {"other_google_products": True},
            "web_and_app_activity": True,
            "dma_linked_services": False,
        },
    )
    assert ev_dma_missing.status_code == 200
    assert ev_dma_missing.json()["allowed"] is False
    assert any(
        "DMA linked services" in r for r in ev_dma_missing.json()["blocking_reasons"]
    )

    ev_dma_ok = client.post(
        "/api/v1/smart-features/evaluate",
        json={
            "profile_id": "eu-dma",
            "region": "FR",
            "account_type": "personal",
            "capability": "wallet_tickets_loyalty_cards",
            "settings_override": {"other_google_products": True},
            "web_and_app_activity": True,
            "dma_linked_services": True,
        },
    )
    assert ev_dma_ok.status_code == 200
    assert ev_dma_ok.json()["allowed"] is True


def test_unknown_capability_returns_404():
    res = client.post(
        "/api/v1/smart-features/evaluate",
        json={"capability": "nonexistent_capability"},
    )
    assert res.status_code == 404


def test_guardian_policy_enforces_smart_feature_consent():
    # Blocked in DE when no explicit opt-in is passed
    assert (
        is_unconsented_workspace_smart_call(
            {"smart_capability": "gemini_drive_cross_reference", "region": "DE"}
        )
        is True
    )
    # Allowed in DE when explicit google_workspace opt-in is active
    assert (
        is_unconsented_workspace_smart_call(
            {
                "smart_capability": "gemini_drive_cross_reference",
                "region": "DE",
                "smart_feature_settings": {"google_workspace": True},
            }
        )
        is False
    )
    policies = build_guardian_safety_policies(repo_root)
    assert len(policies) >= 5


def test_homepage_ui_console_and_llms_txt_integration():
    home = client.get("/")
    assert home.status_code == 200
    assert 'id="smart-features-open-btn"' in home.text
    assert 'id="smart-features-modal"' in home.text
    assert 'type="checkbox" switch' in home.text

    llms = client.get("/llms.txt")
    assert llms.status_code == 200
    assert "/api/v1/smart-features/policy" in llms.text

    console = client.get("/api/v1/console/state")
    assert console.status_code == 200
    sf_gov = console.json()["smart_features_governance"]
    assert sf_gov["status"] == "ACTIVE"
    assert sf_gov["tiers"] == 3
