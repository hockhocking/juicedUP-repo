"""Unit tests for /periodic-table-ai, sitemap registration, HH050 gate, and FastMCP dispatch."""

import json
import re
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

repo_root = Path(__file__).resolve().parents[2]
backend_path = repo_root / "backend"
for path in (str(repo_root), str(backend_path)):
    if path not in sys.path:
        sys.path.insert(0, path)

from backend.app import app  # noqa: E402

client = TestClient(app)


def _extract_json_ld(html: str) -> dict:
    match = re.search(
        r'<script type="application/ld\+json"(?: nonce="[^"]*")?>\s*(\{.*?\})\s*</script>',
        html,
        re.DOTALL,
    )
    assert match is not None, "JSON-LD script block not found"
    return json.loads(match.group(1))


def test_periodic_table_ai_page_ssr_and_seo():
    res = client.get("/periodic-table-ai")
    assert res.status_code == 200
    headers = {k.lower(): v for k, v in res.headers.items()}
    assert headers["link"] == '<https://ejesse.com/periodic-table-ai>; rel="canonical"'
    assert headers["content-language"] == "en"
    assert "x-robots-tag" not in headers

    html = res.text
    assert (
        '<link rel="canonical" href="https://ejesse.com/periodic-table-ai" />' in html
    )
    assert "03.GENAI / BIB-710.PT72" in html
    assert "<search " in html
    assert html.count('class="pt-tile ') == 17

    ld = _extract_json_ld(html)
    graph = {node["@type"]: node for node in ld["@graph"]}
    assert {"WebPage", "Dataset", "BreadcrumbList"} <= set(graph.keys())
    assert (
        graph["Dataset"]["distribution"][0]["contentUrl"]
        == "https://ejesse.com/api/v1/mcp/periodic-table-ai"
    )

    head_res = client.head("/periodic-table-ai")
    assert head_res.status_code == 200


def test_sitemap_and_primary_nav_registration():
    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    assert "<loc>https://ejesse.com/periodic-table-ai</loc>" in sitemap.text
    assert "<priority>0.85</priority>" in sitemap.text

    for page_path in ("/", "/cards"):
        res = client.get(page_path)
        assert res.status_code == 200
        assert 'href="/periodic-table-ai"' in res.text


def test_fastmcp_catalog_get_endpoint():
    res = client.get("/api/v1/mcp/periodic-table-ai")
    assert res.status_code == 200
    body = res.json()
    assert body["metadata"]["call_number"] == "03.GENAI / BIB-710.PT72"
    assert len(body["elements"]) == 17
    assert len(body["rows"]) == 4
    assert len(body["families"]) == 5
    assert len(body["catalog_sha256"]) == 64


def test_hh050_f_block_gate_locked_vs_cleared():
    # Locked HH050 must block f-Block element (GR)
    locked = client.post(
        "/api/v1/mcp/periodic-table-ai",
        json={
            "elements": ["PR", "GR"],
            "hh050_cleared": False,
            "intent": "test-f-block-locked",
        },
    )
    assert locked.status_code == 403
    locked_body = locked.json()
    assert locked_body["status"] == "HH050_GATE_LOCKED"
    assert locked_body["blocked_elements"] == ["GR"]
    assert locked_body["hh050_cleared"] is False

    # Cleared HH050 allows f-Block elements and returns DRY_RUN_VALIDATED
    cleared = client.post(
        "/api/v1/mcp/periodic-table-ai",
        json={
            "elements": ["PR", "RG", "GR", "IN"],
            "hh050_cleared": True,
            "intent": "test-f-block-cleared",
        },
    )
    assert cleared.status_code == 200
    cleared_body = cleared.json()
    assert cleared_body["status"] == "DRY_RUN_VALIDATED"
    assert cleared_body["mode"] == "dry_run"
    assert cleared_body["upstream_configured"] is False
    assert len(cleared_body["payload_sha256"]) == 64
    assert cleared_body["diagnostics"]["hh050_gate_status"] == "CLEARED"
    assert len(cleared_body["diagnostics"]["skill_stack_plan"]) == 5


def test_unguarded_agent_gap_diagnostic():
    res = client.post(
        "/api/v1/mcp/periodic-table-ai",
        json={"elements": ["PR", "AG"], "hh050_cleared": False},
    )
    assert res.status_code == 200
    codes = {w["code"] for w in res.json()["diagnostics"]["warnings"]}
    assert "UNGUARDED_AGENT_GAP" in codes


def test_live_upstream_dispatch_with_hmac(monkeypatch):
    monkeypatch.setenv("MAYPO_FASTMCP_URL", "https://mcp.example.invalid/dispatch")
    monkeypatch.setenv("MPL_WEBHOOK_HMAC_SECRET", "test-secret-key")

    captured = {}

    def fake_post(url, body_bytes, signature):
        captured["url"] = url
        captured["signature"] = signature
        return {"ok": True, "http_status": 200, "body": {"accepted": True}}

    with patch(
        "backend.routes.periodic_table_ai._post_upstream", side_effect=fake_post
    ):
        res = client.post(
            "/api/v1/mcp/periodic-table-ai",
            json={"elements": ["PR", "FW", "GR"], "hh050_cleared": True},
        )

    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "UPSTREAM_DISPATCHED"
    assert body["mode"] == "live_upstream"
    assert body["hmac_signed"] is True
    assert captured["url"] == "https://mcp.example.invalid/dispatch"
    assert captured["signature"].startswith("sha256=")
