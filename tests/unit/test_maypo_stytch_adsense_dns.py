"""Tests for Maypo (/Maypo & /maypo), Periodic Table of AI (/ai-elements),
Google AdSense (ca-pub-7390267678780075 + /ads.txt), Stytch Tier 1 HITL auth,
and Split-Domain IONOS vs Google Workspace mail DNS invariants.
"""

from __future__ import annotations

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from backend.app import app
from backend.edge_ops.juicedup_edge_controller import (
    SplitMailInvariantError,
    plan_split_domain_dns_repair,
    validate_dns_record_set,
)

client = TestClient(app)


def test_maypo_live_routes_case_insensitive_and_seo():
    for path in ("/Maypo", "/maypo", "/Maypo/consult"):
        res = client.get(path)
        assert res.status_code == 200, f"{path} returned {res.status_code}"
        assert '<link rel="canonical" href="https://ejesse.com/Maypo" />' in res.text
        assert "Maypo Enterprise AI Consulting" in res.text
        assert "Stytch Identity" in res.text
        assert res.headers["link"] == '<https://ejesse.com/Maypo>; rel="canonical"'

    head_res = client.head("/Maypo")
    assert head_res.status_code == 200


def test_google_adsense_script_with_csp_nonce_and_ads_txt():
    for path in ("/", "/Maypo", "/cards", "/ai-elements", "/studio"):
        res = client.get(path)
        assert res.status_code == 200
        assert "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-7390267678780075" in res.text
        assert 'nonce="' in res.text

    ads = client.get("/ads.txt")
    assert ads.status_code == 200
    assert ads.text.strip() == "google.com, pub-7390267678780075, DIRECT, f08c47fec0942fa0"


def test_periodic_table_of_ai_endpoints_and_ga01_guardrails():
    page = client.get("/ai-elements")
    assert page.status_code == 200
    assert "17-Element Periodic Table of AI" in page.text

    api_list = client.get("/api/ai-elements")
    assert api_list.status_code == 200
    payload = api_list.json()
    assert payload["element_count"] == 17
    assert len(payload["elements"]) == 17
    assert len(payload["gemini4_models"]) == 4
    assert len(payload["council_agents"]) == 3

    ag = client.get("/api/ai-elements/AG")
    assert ag.status_code == 200
    assert ag.json()["anchor_card_id"] == "HH005"

    # GA-01 blocks AG without GR + RT
    blocked = client.post("/api/ai-elements/validate-stack", json={"symbols": ["PR", "AG"]})
    assert blocked.status_code == 200
    assert blocked.json()["verdict"] == "GA-01_BLOCK"

    # With GR + RT but no Stytch session -> STEP_UP_REQUIRED
    step_up = client.post(
        "/api/ai-elements/validate-stack",
        json={"symbols": ["PR", "AG", "GR", "RT"]},
    )
    assert step_up.status_code == 200
    assert step_up.json()["verdict"] == "STEP_UP_REQUIRED"

    # With verified Stytch GA-01 token -> GA-01_APPROVED
    approved = client.post(
        "/api/ai-elements/validate-stack",
        json={"symbols": ["PR", "AG", "GR", "RT"], "session_token": "stytch_test_ga01_token"},
    )
    assert approved.status_code == 200
    assert approved.json()["verdict"] == "GA-01_APPROVED"


def test_stytch_session_and_hitl_gates_fail_closed_in_production(monkeypatch):
    status_res = client.get("/api/v1/auth/status")
    assert status_res.status_code == 200
    assert status_res.json()["provider"] == "stytch"

    # Dev fallback verifies GA-01 token
    ok_verify = client.post("/api/v1/auth/verify", json={"session_token": "stytch_test_ga01_token"})
    assert ok_verify.status_code == 200
    assert "STRICT_CANON_LOCK" in ok_verify.json()["authorized_gates"]

    # Analytics agent AA-01 lacks TIER_1_HITL scope
    denied_hitl = client.post(
        "/api/v1/auth/hitl-authorize",
        json={
            "operation": "POST /api/edge/apply-dns",
            "governance_gate": "TIER_1_HITL",
            "session_token": "stytch_test_aa01_token",
        },
    )
    assert denied_hitl.status_code == 403
    assert denied_hitl.json()["decision"] == "DENY"

    # Production environment fails closed when live Stytch credentials are unset
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.delenv("STYTCH_PROJECT_ID", raising=False)
    monkeypatch.delenv("STYTCH_SECRET", raising=False)
    prod_verify = client.post("/api/v1/auth/verify", json={"session_token": "stytch_test_ga01_token"})
    assert prod_verify.status_code == 401
    assert prod_verify.json()["mode"] == "unconfigured_fail_closed"


def test_split_domain_ionos_vs_google_workspace_mail_invariants():
    # Live baseline had Google MX on apex ejesse.com and missing SPF/DMARC on www.ejesse.com
    live_baseline = [
        {"id": "1", "name": "ejesse.com", "type": "A", "content": "76.76.21.21"},
        {"id": "2", "name": "ejesse.com", "type": "MX", "content": "aspmx.l.google.com", "prio": 1},
        {"id": "3", "name": "ejesse.com", "type": "MX", "content": "alt1.aspmx.l.google.com", "prio": 5},
        {
            "id": "4",
            "name": "ejesse.com",
            "type": "TXT",
            "content": "google-site-verification=wS6nBny1-3TPSsCGwwnKkAU6fKY6-Nyun2a9V-Zqu4E",
        },
        {"id": "5", "name": "www.ejesse.com", "type": "A", "content": "76.76.21.21"},
        {"id": "6", "name": "www.ejesse.com", "type": "MX", "content": "smtp.google.com", "prio": 1},
    ]
    plan = plan_split_domain_dns_repair(live_baseline)
    assert plan["invariants_verified"] is True

    deleted_contents = {r["content"] for r in plan["records_to_delete"]}
    assert "aspmx.l.google.com" in deleted_contents
    assert "alt1.aspmx.l.google.com" in deleted_contents
    # Google site verification TXT must NOT be deleted
    assert "google-site-verification=wS6nBny1-3TPSsCGwwnKkAU6fKY6-Nyun2a9V-Zqu4E" not in deleted_contents

    created = {(r["name"], r["type"], r["content"]) for r in plan["records_to_create"]}
    # Apex @ejesse.com -> IONOS Mail ONLY
    assert ("ejesse.com", "MX", "mx00.ionos.com") in created
    assert ("ejesse.com", "MX", "mx01.ionos.com") in created
    assert ("ejesse.com", "TXT", "v=spf1 include:_spf-us.ionos.com ~all") in created
    # Subdomain @www.ejesse.com -> Google SPF + DMARC added, smtp.google.com preserved
    assert ("www.ejesse.com", "TXT", "v=spf1 include:_spf.google.com ~all") in created
    assert (
        "_dmarc.www.ejesse.com",
        "TXT",
        "v=DMARC1; p=none; rua=mailto:jesseleroycampbell@gmail.com",
    ) in created

    # Hard invariant checks reject CNAME on www, Google MX on apex, or IONOS MX on www
    with pytest.raises(SplitMailInvariantError):
        validate_dns_record_set([{"name": "www.ejesse.com", "type": "CNAME", "content": "cname.vercel-dns.com"}])

    with pytest.raises(SplitMailInvariantError):
        validate_dns_record_set([{"name": "ejesse.com", "type": "MX", "content": "smtp.google.com"}])

    with pytest.raises(SplitMailInvariantError):
        validate_dns_record_set([{"name": "www.ejesse.com", "type": "MX", "content": "mx00.ionos.com"}])


def test_workflow_to_skill_migration_completed():
    repo_root = Path(__file__).resolve().parents[2]
    assert (repo_root / ".skills" / "gemini-api-dev" / "SKILL.md.bak").is_file()
    assert (repo_root / ".agents" / "skills" / "gemini-api-dev" / "SKILL.md").is_file()
    assert (repo_root / ".agents" / "skills" / "stytch-hitl-auth" / "SKILL.md").is_file()
    assert (repo_root / ".agents" / "skills" / "periodic-table-hustle" / "SKILL.md").is_file()
    assert (repo_root / ".agents" / "skills" / "ionos-vercel-edge-ops" / "SKILL.md").is_file()
    assert (repo_root / ".agents" / "environment.json").is_file()
