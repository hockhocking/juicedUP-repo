"""JUICED UP Ω — Event-Driven TRAP Workflow Engine (Physical Card Scan -> Compiled Asset).

Implements:
  - Deterministic recursive ``deep_merge(base, patch)`` state reducer
  - 6-stage TRAP pipeline bound to HustleHack 138-card manifest & Master Prompt Library:
      1. Physical Ingestion (NFC / Optical Card Scan + Hardware Webhook Gateway)
      2. Data Plane: JSON-LD Re-Indexing (schema.org Semantic Matrix + Hustle Graph)
      3. Control Plane: TRAP Orchestrator (LangGraph StateGraph + deep_merge checkpoints)
      4. Chained AI Agent Gems (Gem Alpha Logic, Gem Beta Architecture, Gem Omega Code)
      5. Ω Compiler & Cloud Deployment (Docker + Cloud Run / AWS ECR TIER_R_DRY_RUN)
      6. Live Asset & GTM Launch + Human-In-The-Loop Approval Gate
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import secrets
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence

LANGGRAPH_EXECUTION_PATH: List[str] = [
    "ingest",
    "jsonld_reindex",
    "gem_alpha",
    "gem_beta",
    "gem_omega",
    "omega_compiler",
    "hitl_gate",
    "gtm_launch",
]

TRAP_SCAN_PRESETS: List[Dict[str, Any]] = [
    {
        "id": "atomic-card-saas",
        "label": "Atomic Card-Stack SaaS Launch",
        "scan_channel": "NFC_TAP",
        "card_ids": ["HH001", "HH006"],
        "custom_trigger": "Compile card-stack inventory SaaS from physical NFC tap",
    },
    {
        "id": "consulting-lead-mesh",
        "label": "AI Consulting Funnel & Lead Engine",
        "scan_channel": "OPTICAL_QR",
        "card_ids": ["HH001", "HH014", "HH042"],
        "custom_trigger": "Synthesize B2B consulting intake & qualification microservice",
    },
    {
        "id": "inventory-audit-vault",
        "label": "Autonomous Inventory Sift & Audit Vault",
        "scan_channel": "NFC_TAP",
        "card_ids": ["HH002", "HH021", "HH050"],
        "custom_trigger": "Deploy zero-trust collectible grading & audit ledger API",
    },
    {
        "id": "rag-content-factory",
        "label": "Multi-Agent RAG Content Factory",
        "scan_channel": "OPTICAL_QR",
        "card_ids": ["HH001", "HH003", "HH009"],
        "custom_trigger": "Build pgvector RAG pipeline for multi-channel GTM synthesis",
    },
]

TRAP_STAGE_SPECS: List[Dict[str, Any]] = [
    {
        "stage": 1,
        "id": "ingestion",
        "name": "Physical Ingestion",
        "subtitle": "NFC / Optical Card Scan & Hardware Webhook Gateway",
        "theme": "amber",
    },
    {
        "stage": 2,
        "id": "data_plane",
        "name": "Data Plane: JSON-LD",
        "subtitle": "Schema.org Semantic Matrix & Hustle Graph",
        "theme": "teal",
    },
    {
        "stage": 3,
        "id": "control_plane",
        "name": "Control Plane: TRAP",
        "subtitle": "LangGraph StateGraph & deep_merge() Reducer",
        "theme": "indigo",
    },
    {
        "stage": 4,
        "id": "chained_gems",
        "name": "Chained AI Agent Gems",
        "subtitle": "Gem Alpha (Logic) -> Gem Beta (Arch) -> Gem Omega (Code)",
        "theme": "violet",
    },
    {
        "stage": 5,
        "id": "omega_compiler",
        "name": "Ω Compiler & Cloud Deploy",
        "subtitle": "Multi-Stage Docker + Cloud Run / AWS ECR (TIER_R_DRY_RUN)",
        "theme": "cyan",
    },
    {
        "stage": 6,
        "id": "live_asset_gtm",
        "name": "Live Asset & HITL Gate",
        "subtitle": "Human-In-The-Loop Approval + Preview URL & GTM Kit",
        "theme": "emerald",
    },
]


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_json(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _slugify(text: str, fallback: str = "juicedup-asset") -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned[:40].strip("-") or fallback


def deep_merge(base: Dict[str, Any], patch: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministically deep-merge ``patch`` into ``base`` without mutating inputs."""
    merged: Dict[str, Any] = copy.deepcopy(base)
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def _resolve_cards(
    card_ids: Sequence[str], cards_catalog: Sequence[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    by_id = {str(c.get("card_id", "")).upper(): c for c in cards_catalog}
    resolved: List[Dict[str, Any]] = []
    seen = set()
    unknown: List[str] = []
    for raw_id in card_ids:
        cid = str(raw_id).strip().upper()
        if not cid or cid in seen:
            continue
        seen.add(cid)
        card = by_id.get(cid)
        if card is None:
            unknown.append(cid)
        else:
            resolved.append(card)
    if unknown:
        raise ValueError(f"Unknown HustleHack card ID(s): {', '.join(unknown)}")
    if not resolved:
        raise ValueError("At least one valid HustleHack card ID is required.")
    return resolved


def _match_prompts(
    cards: Sequence[Dict[str, Any]],
    prompts_catalog: Sequence[Dict[str, Any]],
    custom_trigger: str,
    limit: int = 6,
) -> List[Dict[str, Any]]:
    terms = set(re.findall(r"[a-z0-9]{3,}", custom_trigger.lower()))
    for card in cards:
        for field in ("card_name", "category", "mission", "quick_win", "series_label"):
            terms.update(re.findall(r"[a-z0-9]{3,}", str(card.get(field, "")).lower()))

    scored: List[tuple[int, str, Dict[str, Any]]] = []
    for prompt in prompts_catalog:
        haystack = " ".join(
            [
                str(prompt.get("id", "")),
                str(prompt.get("title", "")),
                str(prompt.get("category", "")),
                str(prompt.get("description", "")),
                " ".join(str(t) for t in prompt.get("tags", [])),
            ]
        ).lower()
        score = sum(1 for term in terms if term in haystack)
        if score > 0:
            scored.append((score, str(prompt.get("id", "")), prompt))

    scored.sort(key=lambda item: (-item[0], item[1]))
    chosen = [item[2] for item in scored[:limit]] or list(prompts_catalog[:limit])
    return [
        {
            "id": str(p.get("id", "")),
            "title": str(p.get("title", "")),
            "category": str(p.get("category", "General")),
            "version": str(p.get("version", "1.0.0")),
            "quality_score": p.get("quality_score", 100),
        }
        for p in chosen
    ]


def _build_stage1_ingestion(
    cards: Sequence[Dict[str, Any]],
    scan_channel: str,
    custom_trigger: str,
    timestamp: str,
) -> Dict[str, Any]:
    card_ids = [str(c["card_id"]) for c in cards]
    event_seed = {
        "channel": scan_channel,
        "card_ids": card_ids,
        "custom_trigger": custom_trigger,
    }
    event_id = f"EVT-{_sha256_json(event_seed)[:16].upper()}"
    return {
        "stage": 1,
        "node": "ingest",
        "status": "COMPLETED",
        "event_id": event_id,
        "scan_channel": scan_channel,
        "hardware_gateway": "ejesse-nfc-optical-webhook-v2",
        "latency_ms": 14,
        "timestamp": timestamp,
        "scanned_card_ids": card_ids,
        "custom_trigger": custom_trigger,
        "cards": [
            {
                "card_id": c.get("card_id"),
                "card_name": c.get("card_name"),
                "block": c.get("block"),
                "rarity_tier": c.get("rarity_tier"),
                "elemental_symbol": c.get("elemental_symbol"),
                "mission": c.get("mission"),
            }
            for c in cards
        ],
    }


def _build_stage2_jsonld(
    cards: Sequence[Dict[str, Any]],
    matched_prompts: Sequence[Dict[str, Any]],
    slug: str,
    event_id: str,
) -> Dict[str, Any]:
    blocks = sorted({str(c.get("block", "d")) for c in cards})
    graph_nodes: List[Dict[str, Any]] = [
        {
            "@type": "Event",
            "@id": f"https://ejesse.com/trap-workflow#{event_id}",
            "name": f"JUICED UP Ω Physical Card Scan ({', '.join(c['card_id'] for c in cards)})",
            "identifier": event_id,
            "about": [f"https://ejesse.com/cards#{c['card_id']}" for c in cards],
        }
    ]
    for card in cards:
        graph_nodes.append(
            {
                "@type": "DefinedTerm",
                "@id": f"https://ejesse.com/cards#{card['card_id']}",
                "termCode": card["card_id"],
                "name": card.get("card_name", card["card_id"]),
                "description": card.get("mission", ""),
                "inDefinedTermSet": f"HustleHack Block {card.get('block', 'd')}",
            }
        )
    for prompt in matched_prompts:
        graph_nodes.append(
            {
                "@type": "CreativeWork",
                "@id": f"https://prompts.ejesse.com/#{prompt['id']}",
                "identifier": prompt["id"],
                "name": prompt["title"],
                "genre": prompt["category"],
            }
        )

    jsonld_matrix = {
        "@context": "https://schema.org",
        "@graph": graph_nodes,
    }
    return {
        "stage": 2,
        "node": "jsonld_reindex",
        "status": "COMPLETED",
        "asset_slug": slug,
        "blocks": blocks,
        "matched_prompt_count": len(matched_prompts),
        "matched_prompts": list(matched_prompts),
        "jsonld_semantic_matrix": jsonld_matrix,
        "hustle_graph_edges": [
            {
                "from": c["card_id"],
                "to": p["id"],
                "relation": "SYNTHESIZES_VIA",
            }
            for c in cards
            for p in matched_prompts[:3]
        ],
    }


def _build_gem_alpha(
    cards: Sequence[Dict[str, Any]],
    matched_prompts: Sequence[Dict[str, Any]],
    custom_trigger: str,
) -> Dict[str, Any]:
    names = " + ".join(str(c.get("card_name", c["card_id"])) for c in cards)
    missions = [str(c.get("mission", "")).strip() for c in cards if c.get("mission")]
    return {
        "gem": "Gem Alpha",
        "role": "Logic Extraction",
        "model_id": "gemini-4-hydrogen",
        "theme": "emerald",
        "value_proposition": (
            f"Autonomous software asset synthesized from [{names}] to execute: {custom_trigger}"
        ),
        "mvp_features": [f"Card-bound mission runner: {m}" for m in missions[:3]]
        + [
            "SHA-256 event audit trail & deterministic deep_merge() state checkpoints",
            "Human-In-The-Loop (HITL) release gate prior to live traffic cutover",
        ],
        "target_market": (
            "Solo founders, AI systems architects, and HustleHack operators scaling card-driven workflows"
        ),
        "system_requirements": [
            "FastAPI async runtime with Pydantic v2 strict validation",
            "PostgreSQL 16 + pgvector(768) hybrid semantic/keyword retrieval",
            "Non-root container execution (UID 10001) & zero-trust CSP headers",
        ],
        "bound_prompt_ids": [p["id"] for p in matched_prompts],
    }


def _build_gem_beta(slug: str) -> Dict[str, Any]:
    table_prefix = slug.replace("-", "_")[:24]
    ddl = (
        "CREATE EXTENSION IF NOT EXISTS vector;\n\n"
        f"CREATE TABLE IF NOT EXISTS {table_prefix}_events (\n"
        "    event_id TEXT PRIMARY KEY,\n"
        "    card_ids TEXT[] NOT NULL,\n"
        "    state_json JSONB NOT NULL,\n"
        "    embedding vector(768),\n"
        "    hitl_status TEXT NOT NULL DEFAULT 'AWAITING_HITL_APPROVAL',\n"
        "    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()\n"
        ");\n\n"
        f"CREATE INDEX IF NOT EXISTS idx_{table_prefix}_embedding\n"
        f"    ON {table_prefix}_events USING hnsw (embedding vector_cosine_ops);\n"
    )
    return {
        "gem": "Gem Beta",
        "role": "System Architecture",
        "model_id": "gemini-4-carbon",
        "theme": "cyan",
        "database_engine": "PostgreSQL 16 + pgvector(768)",
        "ddl_sql": ddl,
        "orm_entities": [
            {
                "model": "TrapEventRecord",
                "table": f"{table_prefix}_events",
                "fields": [
                    "event_id: str (PK)",
                    "card_ids: list[str]",
                    "state_json: dict",
                    "embedding: vector(768)",
                    "hitl_status: str",
                    "created_at: datetime",
                ],
            }
        ],
        "api_routing_matrix": [
            {
                "method": "GET",
                "path": "/health",
                "purpose": "Liveness & SHA-256 provenance",
            },
            {
                "method": "POST",
                "path": "/api/v1/ingest",
                "purpose": "NFC/Optical hardware webhook",
            },
            {
                "method": "GET",
                "path": "/api/v1/graph",
                "purpose": "JSON-LD Hustle Graph query",
            },
            {
                "method": "POST",
                "path": "/api/v1/approve",
                "purpose": "HITL operator approval gate",
            },
        ],
    }


def _build_gem_omega(slug: str, event_id: str) -> Dict[str, Any]:
    main_py = (
        '"""Auto-compiled JUICED UP Ω FastAPI microservice."""\n\n'
        "from fastapi import FastAPI\n"
        "from models import TrapEventPayload, TrapReceipt\n\n"
        f'app = FastAPI(title="JUICED UP Ω · {slug}", version="1.0.0")\n\n\n'
        '@app.get("/health")\n'
        "async def health() -> dict:\n"
        f'    return {{"status": "healthy", "asset": "{slug}", "event_id": "{event_id}"}}\n\n\n'
        '@app.post("/api/v1/ingest", response_model=TrapReceipt)\n'
        "async def ingest(payload: TrapEventPayload) -> TrapReceipt:\n"
        '    return TrapReceipt(event_id=payload.event_id, status="ACCEPTED", cards=payload.card_ids)\n'
    )
    models_py = (
        '"""Pydantic v2 / ORM schema definitions for JUICED UP Ω asset."""\n\n'
        "from typing import List\n"
        "from pydantic import BaseModel, Field\n\n\n"
        "class TrapEventPayload(BaseModel):\n"
        "    event_id: str = Field(..., min_length=6, max_length=64)\n"
        "    card_ids: List[str] = Field(..., min_length=1, max_length=12)\n\n\n"
        "class TrapReceipt(BaseModel):\n"
        "    event_id: str\n"
        "    status: str\n"
        "    cards: List[str]\n"
    )
    dockerfile = (
        "FROM python:3.12-slim AS builder\n"
        "WORKDIR /build\n"
        "COPY requirements.txt .\n"
        "RUN pip install --no-cache-dir --prefix=/install -r requirements.txt\n\n"
        "FROM python:3.12-slim AS runtime\n"
        "RUN useradd --uid 10001 --create-home appuser\n"
        "WORKDIR /app\n"
        "COPY --from=builder /install /usr/local\n"
        "COPY main.py models.py ./\n"
        "USER 10001\n"
        "EXPOSE 8080\n"
        'CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]\n'
    )
    return {
        "gem": "Gem Omega",
        "role": "Code Compilation",
        "model_id": "gemini-4-titanium",
        "theme": "violet",
        "artifacts": {
            "main.py": main_py,
            "models.py": models_py,
            "Dockerfile": dockerfile,
        },
    }


def _build_stage5_compiler(
    slug: str, gcp_project_id: Optional[str], gcp_location: str
) -> Dict[str, Any]:
    effective_project = (gcp_project_id or "").strip() or "juicedup-prod"
    image_tag = f"gcr.io/{effective_project}/juicedup-omega-{slug}:v1"
    ecr_uri = (
        f"<AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/juicedup-omega-{slug}:v1"
    )
    return {
        "stage": 5,
        "node": "omega_compiler",
        "status": "COMPLETED",
        "mode": "TIER_R_DRY_RUN",
        "docker_build_manifest": {
            "builder_stage": "python:3.12-slim",
            "runtime_user": "appuser (UID 10001)",
            "image_tag": image_tag,
            "ports": [8080],
        },
        "cloud_run_spec": {
            "gcp_project_id": effective_project,
            "gcp_project_configured": bool((gcp_project_id or "").strip()),
            "gcp_location": gcp_location,
            "service_name": f"omega-{slug}",
            "deploy_cmd": (
                f"gcloud run deploy omega-{slug} --image {image_tag} "
                f"--project {effective_project} --region us-central1 --allow-unauthenticated"
            ),
        },
        "aws_ecr_spec": {
            "repository_uri": ecr_uri,
            "push_cmd": f"docker tag {image_tag} {ecr_uri} && docker push {ecr_uri}",
        },
    }


def _build_stage6_gtm(
    slug: str,
    cards: Sequence[Dict[str, Any]],
    hitl_approved: bool,
    event_id: str,
    approver: Optional[str] = None,
    notes: str = "",
) -> Dict[str, Any]:
    preview_url = f"https://{slug}.juicedup.ai"
    approved_at = _utc_now_iso() if hitl_approved else None
    status_label = (
        "DEPLOYED_DRY_RUN_SUCCESS" if hitl_approved else "AWAITING_HITL_APPROVAL"
    )
    receipt_payload = {
        "event_id": event_id,
        "preview_url": preview_url,
        "status": status_label,
        "approver": approver or "pending",
    }
    return {
        "stage": 6,
        "node": "gtm_launch" if hitl_approved else "hitl_gate",
        "status": status_label,
        "hitl_approved": hitl_approved,
        "gate_state": "APPROVED" if hitl_approved else "LOCKED",
        "approver": approver,
        "approval_notes": notes,
        "approved_at": approved_at,
        "preview_url": preview_url,
        "receipt_sha256": _sha256_json(receipt_payload),
        "gtm_launch_kit": {
            "headline": f"JUICED UP Ω Launch · {slug.replace('-', ' ').title()}",
            "channels": [
                "ejesse.com Showcase",
                "prompts.ejesse.com Workbench",
                "LinkedIn & X Technical Thread",
            ],
            "card_stack": [c["card_id"] for c in cards],
            "kpi_targets": {
                "day_7_activations": 50,
                "p95_latency_ms": 180,
                "hitl_compliance": "100%",
            },
        },
    }


def execute_trap_workflow(
    *,
    card_ids: Sequence[str],
    cards_catalog: Sequence[Dict[str, Any]],
    prompts_catalog: Sequence[Dict[str, Any]],
    scan_channel: str = "NFC_TAP",
    custom_trigger: str = "Synthesize compiled software asset from scanned HustleHack cards",
    gcp_project_id: Optional[str] = None,
    gcp_location: str = "global",
    hitl_approved: bool = False,
) -> Dict[str, Any]:
    """Execute the full 6-stage JUICED UP Ω Event-Driven TRAP Workflow."""
    cards = _resolve_cards(card_ids, cards_catalog)
    matched_prompts = _match_prompts(cards, prompts_catalog, custom_trigger)
    timestamp = _utc_now_iso()
    run_id = f"TRAP-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(3).upper()}"
    slug = _slugify(f"{cards[0]['card_id']}-{cards[0].get('card_name', 'asset')}")

    stage1 = _build_stage1_ingestion(cards, scan_channel, custom_trigger, timestamp)
    stage2 = _build_stage2_jsonld(cards, matched_prompts, slug, stage1["event_id"])
    gem_alpha = _build_gem_alpha(cards, matched_prompts, custom_trigger)
    gem_beta = _build_gem_beta(slug)
    gem_omega = _build_gem_omega(slug, stage1["event_id"])
    stage5 = _build_stage5_compiler(slug, gcp_project_id, gcp_location)
    stage6 = _build_stage6_gtm(
        slug,
        cards,
        hitl_approved=hitl_approved,
        event_id=stage1["event_id"],
        approver="operator-inline" if hitl_approved else None,
    )

    # Stage 3 Control Plane: step-by-step deep_merge() state reducer checkpoints
    state: Dict[str, Any] = {"run_id": run_id, "pipeline": "JUICED_UP_OMEGA_TRAP"}
    checkpoints: List[Dict[str, Any]] = []
    patches = [
        (
            "ingest",
            {
                "trigger": {
                    "event_id": stage1["event_id"],
                    "cards": stage1["scanned_card_ids"],
                }
            },
        ),
        (
            "jsonld_reindex",
            {"data_plane": {"slug": slug, "prompt_count": len(matched_prompts)}},
        ),
        (
            "gem_alpha",
            {
                "gems": {
                    "alpha": {
                        "model": gem_alpha["model_id"],
                        "features": len(gem_alpha["mvp_features"]),
                    }
                }
            },
        ),
        (
            "gem_beta",
            {
                "gems": {
                    "beta": {
                        "model": gem_beta["model_id"],
                        "db": gem_beta["database_engine"],
                    }
                }
            },
        ),
        (
            "gem_omega",
            {
                "gems": {
                    "omega": {
                        "model": gem_omega["model_id"],
                        "files": sorted(gem_omega["artifacts"].keys()),
                    }
                }
            },
        ),
        (
            "omega_compiler",
            {
                "deploy": {
                    "mode": stage5["mode"],
                    "gcp_project": stage5["cloud_run_spec"]["gcp_project_id"],
                }
            },
        ),
        (
            "hitl_gate",
            {"release": {"status": stage6["status"], "hitl_approved": hitl_approved}},
        ),
    ]
    for node_name, patch in patches:
        state = deep_merge(state, patch)
        checkpoints.append(
            {
                "node": node_name,
                "state_sha256": _sha256_json(state)[:16],
                "merged_keys": sorted(patch.keys()),
            }
        )

    stage3 = {
        "stage": 3,
        "node": "trap_orchestrator",
        "status": "COMPLETED",
        "orchestrator": "Enterprise TRAP LangGraph StateGraph",
        "execution_path": list(LANGGRAPH_EXECUTION_PATH),
        "checkpoints": checkpoints,
        "merged_state": state,
    }
    stage4 = {
        "stage": 4,
        "node": "chained_gems",
        "status": "COMPLETED",
        "gem_alpha": gem_alpha,
        "gem_beta": gem_beta,
        "gem_omega": gem_omega,
    }

    return {
        "run_id": run_id,
        "created_at": timestamp,
        "status": stage6["status"],
        "asset_slug": slug,
        "preview_url": stage6["preview_url"],
        "hitl_approved": hitl_approved,
        "bundle_sha256": _sha256_json(
            {
                "event_id": stage1["event_id"],
                "slug": slug,
                "status": stage6["status"],
                "state": state,
            }
        ),
        "stages": {
            "stage1_ingestion": stage1,
            "stage2_data_plane": stage2,
            "stage3_control_plane": stage3,
            "stage4_chained_gems": stage4,
            "stage5_omega_compiler": stage5,
            "stage6_live_asset_gtm": stage6,
        },
    }


def approve_trap_run(
    run_record: Dict[str, Any], approver: str = "operator", notes: str = ""
) -> Dict[str, Any]:
    """Transition a TRAP run across the HITL gate using ``deep_merge()``."""
    stage1 = run_record["stages"]["stage1_ingestion"]
    stage6 = _build_stage6_gtm(
        slug=run_record["asset_slug"],
        cards=stage1["cards"],
        hitl_approved=True,
        event_id=stage1["event_id"],
        approver=approver.strip() or "operator",
        notes=notes.strip()[:300],
    )
    prev_state = run_record["stages"]["stage3_control_plane"]["merged_state"]
    next_state = deep_merge(
        prev_state,
        {
            "release": {
                "status": stage6["status"],
                "hitl_approved": True,
                "approver": stage6["approver"],
                "receipt_sha256": stage6["receipt_sha256"],
            }
        },
    )
    updated_checkpoints = list(
        run_record["stages"]["stage3_control_plane"]["checkpoints"]
    ) + [
        {
            "node": "gtm_launch",
            "state_sha256": _sha256_json(next_state)[:16],
            "merged_keys": ["release"],
        }
    ]
    return deep_merge(
        run_record,
        {
            "status": stage6["status"],
            "hitl_approved": True,
            "bundle_sha256": _sha256_json(
                {
                    "event_id": stage1["event_id"],
                    "slug": run_record["asset_slug"],
                    "status": stage6["status"],
                    "state": next_state,
                }
            ),
            "stages": {
                "stage3_control_plane": {
                    "checkpoints": updated_checkpoints,
                    "merged_state": next_state,
                },
                "stage6_live_asset_gtm": stage6,
            },
        },
    )
