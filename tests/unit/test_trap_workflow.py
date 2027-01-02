"""Unit tests for JUICED UP Ω Event-Driven TRAP Workflow engine, API, and UI."""

from __future__ import annotations

import json
import re

from fastapi.testclient import TestClient

from backend.app import app
from backend.data.trap_workflow import deep_merge

client = TestClient(app)


def _extract_json_ld(html: str) -> dict:
    match = re.search(
        r'<script type="application/ld\+json"(?: nonce="[^"]*")?>\s*(\{.*?\})\s*</script>',
        html,
        re.DOTALL,
    )
    assert match is not None, "JSON-LD script block not found"
    return json.loads(match.group(1))


def test_deep_merge_is_deterministic_and_non_mutating():
    base = {"a": 1, "nested": {"x": 10, "y": 20}, "tags": ["s"]}
    patch = {"nested": {"y": 99, "z": 30}, "tags": ["s", "d"], "b": True}
    merged = deep_merge(base, patch)
    assert merged == {
        "a": 1,
        "nested": {"x": 10, "y": 99, "z": 30},
        "tags": ["s", "d"],
        "b": True,
    }
    # Inputs must remain unmutated
    assert base["nested"] == {"x": 10, "y": 20}
    assert "b" not in base


def test_trap_state_and_6_stage_execution_with_hitl_gate():
    state_res = client.get("/api/v1/trap/state")
    assert state_res.status_code == 200
    state = state_res.json()
    assert state["pipeline"] == "JUICED_UP_OMEGA_TRAP"
    assert state["mode"] == "TIER_R_DRY_RUN"
    assert state["gcp_default_project_hint"] == "juicedup-prod"
    assert len(state["stages"]) == 6
    assert len(state["presets"]) >= 4

    exec_res = client.post(
        "/api/v1/trap/execute",
        json={
            "card_ids": ["HH001", "HH006"],
            "scan_channel": "NFC_TAP",
            "custom_trigger": "Compile card-stack SaaS from physical NFC tap",
            "hitl_approved": False,
        },
    )
    assert exec_res.status_code == 200
    run = exec_res.json()
    assert run["run_id"].startswith("TRAP-")
    assert run["status"] == "AWAITING_HITL_APPROVAL"
    assert run["hitl_approved"] is False
    assert run["preview_url"].startswith("https://")
    assert run["preview_url"].endswith(".juicedup.ai")

    stages = run["stages"]
    assert stages["stage1_ingestion"]["event_id"].startswith("EVT-")
    jsonld = stages["stage2_data_plane"]["jsonld_semantic_matrix"]
    assert jsonld["@context"] == "https://schema.org"
    assert len(jsonld["@graph"]) >= 3

    ctrl = stages["stage3_control_plane"]
    assert ctrl["execution_path"][0] == "ingest"
    assert ctrl["execution_path"][-1] == "gtm_launch"
    assert len(ctrl["checkpoints"]) >= 7

    gems = stages["stage4_chained_gems"]
    assert gems["gem_alpha"]["model_id"] == "gemini-4-hydrogen"
    assert gems["gem_beta"]["model_id"] == "gemini-4-carbon"
    assert "pgvector" in gems["gem_beta"]["database_engine"]
    assert "vector(768)" in gems["gem_beta"]["ddl_sql"]
    assert gems["gem_omega"]["model_id"] == "gemini-4-titanium"
    artifacts = gems["gem_omega"]["artifacts"]
    assert "FastAPI" in artifacts["main.py"]
    assert "BaseModel" in artifacts["models.py"]
    assert "FROM python:3.12-slim" in artifacts["Dockerfile"]
    assert "USER 10001" in artifacts["Dockerfile"]
    assert "gemini-2.5-" not in exec_res.text

    assert stages["stage5_omega_compiler"]["mode"] == "TIER_R_DRY_RUN"
    assert stages["stage6_live_asset_gtm"]["gate_state"] == "LOCKED"

    # Approve via HITL gate
    approve_res = client.post(
        "/api/v1/trap/approve",
        json={
            "run_id": run["run_id"],
            "approver": "qa-operator",
            "notes": "Verified dry-run bundle",
        },
    )
    assert approve_res.status_code == 200
    approved = approve_res.json()
    assert approved["status"] == "DEPLOYED_DRY_RUN_SUCCESS"
    assert approved["hitl_approved"] is True
    assert approved["stages"]["stage6_live_asset_gtm"]["gate_state"] == "APPROVED"
    assert approved["stages"]["stage6_live_asset_gtm"]["receipt_sha256"]


def test_trap_execute_rejects_unknown_card_id():
    res = client.post(
        "/api/v1/trap/execute",
        json={"card_ids": ["HH999999"]},
    )
    assert res.status_code == 422


def test_trap_workflow_ui_seo_csp_and_discovery():
    res = client.get("/trap-workflow")
    assert res.status_code == 200
    html = res.text
    assert 'style="' not in html
    assert 'nonce=""' not in html
    assert '<link rel="canonical" href="https://ejesse.com/trap-workflow" />' in html
    headers = {k.lower(): v for k, v in res.headers.items()}
    assert headers["link"] == '<https://ejesse.com/trap-workflow>; rel="canonical"'
    assert "x-robots-tag" not in headers

    ld = _extract_json_ld(html)
    types = {node["@type"] for node in ld["@graph"]}
    assert {"WebPage", "SoftwareApplication", "BreadcrumbList"} <= types

    alias = client.get("/trap")
    assert alias.status_code == 200
    alias_headers = {k.lower(): v for k, v in alias.headers.items()}
    assert (
        alias_headers["link"] == '<https://ejesse.com/trap-workflow>; rel="canonical"'
    )
    assert alias_headers.get("x-robots-tag") == "noindex, follow"
    assert '<meta name="robots" content="noindex, follow" />' in alias.text

    sitemap = client.get("/sitemap.xml")
    assert "https://ejesse.com/trap-workflow" in sitemap.text

    llms = client.get("/llms.txt")
    assert "https://ejesse.com/trap-workflow" in llms.text
