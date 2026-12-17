"""Unit tests for /periodic-table-ai, GenAI synthesis, element dossiers, HH050 gate, and FastMCP."""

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
from backend.routes.chat import reset_rate_limiter  # noqa: E402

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
    assert 'id="element-dossier-dialog"' in html
    assert html.count('class="pt-tile ') == 17
    assert html.count('class="preset-btn"') == 4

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


def test_fastmcp_catalog_and_element_dossier_endpoints():
    res = client.get("/api/v1/mcp/periodic-table-ai")
    assert res.status_code == 200
    body = res.json()
    assert body["metadata"]["call_number"] == "03.GENAI / BIB-710.PT72"
    assert len(body["elements"]) == 17
    assert len(body["rows"]) == 4
    assert len(body["families"]) == 5
    assert len(body["reaction_presets"]) == 4
    assert body["genai"]["sdk"] == "google-genai"
    assert len(body["catalog_sha256"]) == 64

    dossier = client.get("/api/v1/mcp/periodic-table-ai/elements/RG")
    assert dossier.status_code == 200
    d_body = dossier.json()
    assert d_body["element"]["symbol"] == "RG"
    assert len(d_body["bonded_elements"]) >= 3
    assert any(p["id"] == "rag-safe" for p in d_body["compatible_presets"])

    missing = client.get("/api/v1/mcp/periodic-table-ai/elements/ZZ")
    assert missing.status_code == 404


def test_hh050_f_block_gate_locked_vs_cleared():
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
    assert len(cleared_body["diagnostics"]["active_bonds"]) >= 2
    assert len(cleared_body["diagnostics"]["skill_stack_plan"]) == 5


def test_genai_synthesize_reference_and_hh050_enforcement(monkeypatch):
    reset_rate_limiter()
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("CHAT_API_KEY", raising=False)

    # Blocked when f-Block staged with HH050 locked
    blocked = client.post(
        "/api/v1/mcp/periodic-table-ai/synthesize",
        json={
            "elements": ["PR", "RG", "GR"],
            "hh050_cleared": False,
            "use_case": "Citation-locked knowledge vault",
            "model": "gemini-4-carbon",
        },
    )
    assert blocked.status_code == 403
    assert blocked.json()["status"] == "HH050_GATE_LOCKED"

    # Reference synthesis when cleared
    res = client.post(
        "/api/v1/mcp/periodic-table-ai/synthesize",
        json={
            "elements": ["PR", "EM", "VX", "RG", "GR", "IN"],
            "hh050_cleared": True,
            "use_case": "Citation-locked enterprise RAG vault",
            "model": "gemini-4-carbon",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "SYNTHESIZED"
    assert body["mode"] == "reference_synthesis"
    assert body["model"] == "gemini-4-carbon"
    assert "from google import genai" in body["blueprint"]["genai_starter_code"]
    assert body["blueprint"]["reaction_formula"] == "PR + EM + VX + RG + GR + IN"


def test_genai_synthesize_live_mocked_and_sse_stream(monkeypatch):
    reset_rate_limiter()
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("CHAT_API_KEY", "test-chat-secret")

    with patch(
        "backend.routes.periodic_table_ai._run_live_genai_synthesis",
        return_value="## Live Gemini 4 Architecture\nVerified PR + FC + SM edge router.",
    ):
        res = client.post(
            "/api/v1/mcp/periodic-table-ai/synthesize",
            headers={"Authorization": "Bearer test-chat-secret"},
            json={
                "elements": ["PR", "FC", "SM"],
                "hh050_cleared": False,
                "use_case": "Sub-100ms intent router",
                "model": "gemini-3.5-flash-lite",
            },
        )
        assert res.status_code == 200
        body = res.json()
        assert body["mode"] == "live_genai"
        assert "Live Gemini 4 Architecture" in body["genai_narrative"]

        stream_res = client.post(
            "/api/v1/mcp/periodic-table-ai/synthesize/stream",
            headers={"Authorization": "Bearer test-chat-secret"},
            json={
                "elements": ["PR", "FC", "SM"],
                "hh050_cleared": False,
                "use_case": "Sub-100ms intent router",
                "model": "gemini-3.5-flash-lite",
            },
        )
        assert stream_res.status_code == 200
        assert "text/event-stream" in stream_res.headers["content-type"]
        assert '"type": "meta"' in stream_res.text
        assert '"type": "chunk"' in stream_res.text
        assert '"type": "done"' in stream_res.text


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


def test_auto_synthesize_new_ai_compound_from_goal(monkeypatch):
    reset_rate_limiter()
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("CHAT_API_KEY", raising=False)

    res = client.post(
        "/api/v1/mcp/periodic-table-ai/compounds/synthesize",
        json={
            "goal": "Autonomous multi-agent RAG compliance auditor with red team guardrails",
            "hh050_cleared": True,
            "model": "gemini-4-neon",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "COMPOUND_SYNTHESIZED"
    cmp = body["compound"]
    assert cmp["auto_selected_elements"] is True
    assert cmp["registry_id"] == "03.PROMPT-SYS-310"
    assert cmp["ga01_verdict"] == "APPROVED"
    assert {"PR", "RG", "GR", "RT", "IN"} <= set(cmp["elements"])
    assert 0 <= cmp["synergy_bps"] <= 10000
    tm = cmp["trinity_mosaic"]
    assert 1 <= tm["C"] <= 10 and 1 <= tm["A"] <= 10 and 1 <= tm["P"] <= 10
    assert tm["total"] <= 24
    assert "from google import genai" in cmp["sdk_snippets"]["python_google_genai"]
    assert 'from "ai"' in cmp["sdk_snippets"]["typescript_vercel_ai_sdk"]

    # Compound appears in Lab Registry
    shelf = client.get("/api/v1/mcp/periodic-table-ai/compounds")
    assert shelf.status_code == 200
    assert any(c["id"] == cmp["id"] for c in shelf.json()["compounds"])


def test_compound_ga01_block_and_live_genai_invention(monkeypatch):
    reset_rate_limiter()
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("CHAT_API_KEY", raising=False)

    # Unguarded AG triggers GA-01 BLOCK and suggests GR + RT
    unsafe = client.post(
        "/api/v1/mcp/periodic-table-ai/compounds/synthesize",
        json={
            "goal": "Fast autonomous worker",
            "elements": ["PR", "FC", "AG"],
            "hh050_cleared": False,
        },
    )
    assert unsafe.status_code == 200
    u_cmp = unsafe.json()["compound"]
    assert u_cmp["ga01_verdict"] == "GA-01 BLOCK"
    assert "GR" in u_cmp["recommended_additions"]
    assert "RT" in u_cmp["recommended_additions"]

    # Mocked live google-genai compound invention
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("CHAT_API_KEY", "test-chat-secret")
    with patch(
        "backend.routes.periodic_table_ai._run_live_genai_compound_invention",
        return_value={
            "name": "Aegis Citation Synthesizer",
            "emergent_thesis": "Combines hybrid RRF retrieval with triple-lock governance.",
            "novel_capabilities": [
                "Zero-hallucination citations",
                "Inline jailbreak shield",
            ],
        },
    ):
        live = client.post(
            "/api/v1/mcp/periodic-table-ai/compounds/synthesize",
            headers={"Authorization": "Bearer test-chat-secret"},
            json={
                "goal": "Enterprise legal knowledge engine",
                "elements": ["PR", "RG", "GR", "IN"],
                "hh050_cleared": True,
                "model": "gemini-4-carbon",
            },
        )
    assert live.status_code == 200
    l_cmp = live.json()["compound"]
    assert l_cmp["synthesis_mode"] == "live_genai"
    assert l_cmp["name"] == "Aegis Citation Synthesizer"
    assert "Zero-hallucination citations" in l_cmp["emergent_properties"]
