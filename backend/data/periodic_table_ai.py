"""Canonical AI Periodic Table (03.GENAI / BIB-710.PT72) data & governance engine.

Synchronized from Master Prompt Library SST:
- 01.ECO-PTH-003 / 03.PROMPT-SYS-280: Martin Keen AI Periodic Table (4 Rows x 5 Families,
  17 Elements) x HustleHack 138-Card Periodic Table (HH001-HH138) Paradigm Sync Blueprint.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Sequence

CATALOG_METADATA: Dict[str, Any] = {
    "call_number": "03.GENAI / BIB-710.PT72",
    "blueprint_id": "01.ECO-PTH-003",
    "registry_id": "03.PROMPT-SYS-280",
    "release_version": "2026.4.0-APEX",
    "framework_source": "Martin Keen (IBM Technology) — The AI Periodic Table (4 Rows x 5 Families)",
    "council_precedence": ["GA-01 (Governor)", "AA-01 (Analytics)", "BA-01 (Builder)"],
    "hh050_gate_card": "HH050",
    "element_count": 17,
    "rows_count": 4,
    "families_count": 5,
}

COMPLEXITY_ROWS: List[Dict[str, Any]] = [
    {
        "row": 1,
        "id": "row1_primitives",
        "name": "Row 1: Primitives",
        "maturity": "Period 1 Foundation (Acquired / Started)",
        "tier": "Tier 2 Elemental Card Table & Vector Primitives",
        "model_routing": "Gemini 4 Hydrogen",
    },
    {
        "row": 2,
        "id": "row2_compositions",
        "name": "Row 2: Compositions",
        "maturity": "Periods 2-3 Early Actions & Growth Systems (Implemented)",
        "tier": "Tier 1 Holographic Scanner & Tier 2 pgvector(768) RRF(k=60) Vault",
        "model_routing": "Gemini 4 Hydrogen / Carbon",
    },
    {
        "row": 3,
        "id": "row3_deployment",
        "name": "Row 3: Deployment",
        "maturity": "Periods 4-5 Scaling & Advanced Operations (Implemented / Mastery)",
        "tier": "Tier 3 FastMCP Containment Cells & Tier 4 Graded Vaulted Slab",
        "model_routing": "Gemini 4 Argon & Carbon",
    },
    {
        "row": 4,
        "id": "row4_emerging",
        "name": "Row 4: Emerging",
        "maturity": "Period 6 & f-Block Secret Juice Edition (HH126-HH138 Mastery)",
        "tier": "Tier 5 Biophysical Neural Infrastructure & Antigravity /swarm",
        "model_routing": "Gemini 4 Neon",
    },
]

FUNCTIONAL_FAMILIES: List[Dict[str, Any]] = [
    {
        "col": 1,
        "id": "G1",
        "name": "G1: Reactive",
        "scope": "Control, Action, Autonomy",
        "orbital_block": "p-Block",
        "council_owner": "BA-01 (Builder)",
        "anchor_cards": ["HH005", "HH009", "HH042"],
    },
    {
        "col": 2,
        "id": "G2",
        "name": "G2: Retrieval",
        "scope": "Search, Memory, Adaptation",
        "orbital_block": "d-Block",
        "council_owner": "AA-01 (Analytics)",
        "anchor_cards": ["HH002", "HH004", "HH012"],
    },
    {
        "col": 3,
        "id": "G3",
        "name": "G3: Orchestration",
        "scope": "Combining Elements",
        "orbital_block": "Cross-Block",
        "council_owner": "BA-01 / AA-01",
        "anchor_cards": ["HH001", "HH050"],
    },
    {
        "col": 4,
        "id": "G4",
        "name": "G4: Validation",
        "scope": "Safety & Reliability",
        "orbital_block": "f-Block",
        "council_owner": "GA-01 (Governor)",
        "anchor_cards": ["HH120", "HH126", "HH138"],
    },
    {
        "col": 5,
        "id": "G5",
        "name": "G5: Models",
        "scope": "Foundational Capabilities",
        "orbital_block": "Tier 5 Neural",
        "council_owner": "AA-01 / GA-01",
        "anchor_cards": ["HH012", "HH138"],
    },
]

PERIODIC_TABLE_ELEMENTS: List[Dict[str, Any]] = [
    {
        "atomic_number": 1,
        "symbol": "PR",
        "name": "Prompts",
        "row": 1,
        "row_label": "Row 1: Primitives",
        "col": 1,
        "family": "G1",
        "family_label": "G1: Reactive",
        "block": "s-Block",
        "anchor_card": "HH005",
        "tier": "Tier 2 System Context & Prompt Registers",
        "model": "Gemini 4 Hydrogen",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "Structured instructions and zero-trust XML system registers governing model behavior.",
    },
    {
        "atomic_number": 2,
        "symbol": "EM",
        "name": "Embeddings",
        "row": 1,
        "row_label": "Row 1: Primitives",
        "col": 2,
        "family": "G2",
        "family_label": "G2: Retrieval",
        "block": "d-Block",
        "anchor_card": "HH002",
        "tier": "Tier 2 pgvector(768) Dense Vector Space",
        "model": "Gemini 4 Hydrogen",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "Dense semantic vector representations powering similarity search and memory indexing.",
    },
    {
        "atomic_number": 3,
        "symbol": "LG",
        "name": "Large Language Models",
        "row": 1,
        "row_label": "Row 1: Primitives",
        "col": 5,
        "family": "G5",
        "family_label": "G5: Models",
        "block": "d-Block",
        "anchor_card": "HH012",
        "tier": "Tier 5 Foundation Core Engine",
        "model": "Gemini 4 Hydrogen / Carbon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": False,
        "summary": "General-purpose foundation language models serving as reasoning and generation engines.",
    },
    {
        "atomic_number": 4,
        "symbol": "FC",
        "name": "Function Calling",
        "row": 2,
        "row_label": "Row 2: Compositions",
        "col": 1,
        "family": "G1",
        "family_label": "G1: Reactive",
        "block": "p-Block",
        "anchor_card": "HH009",
        "tier": "Tier 3 FastMCP Tool Binding Interfaces",
        "model": "Gemini 4 Carbon",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "Deterministic schema-bound tool invocation bridging models to APIs and MCP servers.",
    },
    {
        "atomic_number": 5,
        "symbol": "VX",
        "name": "Vector Databases",
        "row": 2,
        "row_label": "Row 2: Compositions",
        "col": 2,
        "family": "G2",
        "family_label": "G2: Retrieval",
        "block": "d-Block",
        "anchor_card": "HH004",
        "tier": "Tier 2 Kenyon-Pruned Indexing Engine",
        "model": "Gemini 4 Carbon",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "High-recall HNSW/ANN indices storing chunked knowledge vaults for sub-50ms retrieval.",
    },
    {
        "atomic_number": 6,
        "symbol": "RG",
        "name": "RAG",
        "row": 2,
        "row_label": "Row 2: Compositions",
        "col": 3,
        "family": "G3",
        "family_label": "G3: Orchestration",
        "block": "Cross-Block",
        "anchor_card": "HH001",
        "tier": "Tier 2 Hybrid Sparse-Dense Search Pipeline",
        "model": "Gemini 4 Carbon",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "Retrieval-Augmented Generation grounding responses with Reciprocal Rank Fusion (RRF).",
    },
    {
        "atomic_number": 7,
        "symbol": "GR",
        "name": "Guardrails",
        "row": 2,
        "row_label": "Row 2: Compositions",
        "col": 4,
        "family": "G4",
        "family_label": "G4: Validation",
        "block": "f-Block",
        "anchor_card": "HH120",
        "tier": "Tier 4 Inline Input-Output Safety Filters",
        "model": "Gemini 4 Carbon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": True,
        "summary": "Inline policy filters enforcing air-gapped safety, PII scrubbing, and schema bounds.",
    },
    {
        "atomic_number": 8,
        "symbol": "M",
        "name": "Multi-modal Models",
        "row": 2,
        "row_label": "Row 2: Compositions",
        "col": 5,
        "family": "G5",
        "family_label": "G5: Models",
        "block": "d-Block",
        "anchor_card": "HH012",
        "tier": "Tier 5 Audio-Visual-Spatial Modality Core",
        "model": "Gemini 4 Carbon / Veo 3.1",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": False,
        "summary": "Unified vision, audio, video, and text models enabling cross-modal synthesis.",
    },
    {
        "atomic_number": 9,
        "symbol": "AG",
        "name": "Agents",
        "row": 3,
        "row_label": "Row 3: Deployment",
        "col": 1,
        "family": "G1",
        "family_label": "G1: Reactive",
        "block": "p-Block",
        "anchor_card": "HH042",
        "tier": "Tier 3 Autonomous Worker Protocol",
        "model": "Gemini 4 Argon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": False,
        "summary": "Goal-directed autonomous loops combining planning, memory, and tool execution.",
    },
    {
        "atomic_number": 10,
        "symbol": "FT",
        "name": "Fine-tuning",
        "row": 3,
        "row_label": "Row 3: Deployment",
        "col": 2,
        "family": "G2",
        "family_label": "G2: Retrieval",
        "block": "d-Block",
        "anchor_card": "HH020",
        "tier": "Tier 4 Custom Parameter Weight Adaptations",
        "model": "Gemini 4 Argon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": False,
        "summary": "Supervised and preference-aligned weight specialization for domain-locked accuracy.",
    },
    {
        "atomic_number": 11,
        "symbol": "FW",
        "name": "Frameworks",
        "row": 3,
        "row_label": "Row 3: Deployment",
        "col": 3,
        "family": "G3",
        "family_label": "G3: Orchestration",
        "block": "Cross-Block",
        "anchor_card": "HH050",
        "tier": "Tier 3 SkillStackPlan Execution DAG",
        "model": "Gemini 4 Carbon",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "Composable orchestration runtimes enforcing acyclic DAG execution and state transitions.",
    },
    {
        "atomic_number": 12,
        "symbol": "RT",
        "name": "Red Teaming",
        "row": 3,
        "row_label": "Row 3: Deployment",
        "col": 4,
        "family": "G4",
        "family_label": "G4: Validation",
        "block": "f-Block",
        "anchor_card": "HH126",
        "tier": "Tier 4 Adversarial Stress Testing Engine",
        "model": "Gemini 4 Argon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": True,
        "summary": "Adversarial probing, prompt-injection audits, and automated jailbreak stress suites.",
    },
    {
        "atomic_number": 13,
        "symbol": "SM",
        "name": "Small Models",
        "row": 3,
        "row_label": "Row 3: Deployment",
        "col": 5,
        "family": "G5",
        "family_label": "G5: Models",
        "block": "d-Block",
        "anchor_card": "HH015",
        "tier": "Tier 3 Low-Latency Edge Runtimes",
        "model": "Gemini 3.8 Flash",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "High-throughput, low-cost distilled models for edge classification and fast routing.",
    },
    {
        "atomic_number": 14,
        "symbol": "MA",
        "name": "Multi-agent Systems",
        "row": 4,
        "row_label": "Row 4: Emerging",
        "col": 1,
        "family": "G1",
        "family_label": "G1: Reactive",
        "block": "p-Block",
        "anchor_card": "HH090",
        "tier": "Tier 5 Antigravity Swarm Mesh Topology",
        "model": "Gemini 4 Neon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": False,
        "summary": "Coordinated specialist agent swarms with council precedence and shared message boards.",
    },
    {
        "atomic_number": 15,
        "symbol": "SY",
        "name": "Synthetic Data",
        "row": 4,
        "row_label": "Row 4: Emerging",
        "col": 2,
        "family": "G2",
        "family_label": "G2: Retrieval",
        "block": "d-Block",
        "anchor_card": "HH085",
        "tier": "Tier 4 Automated Dataset Generation",
        "model": "Gemini 4 Argon",
        "governance_gate": "TIER_2_POLICY_BOUND",
        "requires_hh050": False,
        "summary": "Verified synthetic training and evaluation corpora generated under strict rubric filters.",
    },
    {
        "atomic_number": 16,
        "symbol": "IN",
        "name": "Interpretability",
        "row": 4,
        "row_label": "Row 4: Emerging",
        "col": 4,
        "family": "G4",
        "family_label": "G4: Validation",
        "block": "f-Block",
        "anchor_card": "HH138",
        "tier": "Tier 4 Circuit Tracing & Attribution",
        "model": "Gemini 4 Neon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": True,
        "summary": "Citation-locked attribution, circuit tracing, and explainable decision provenance.",
    },
    {
        "atomic_number": 17,
        "symbol": "TH",
        "name": "Thinking Models",
        "row": 4,
        "row_label": "Row 4: Emerging",
        "col": 5,
        "family": "G5",
        "family_label": "G5: Models",
        "block": "f-Block",
        "anchor_card": "HH138",
        "tier": "Tier 5 Deep Reasoning Chain Runtimes",
        "model": "Gemini 4 Neon",
        "governance_gate": "TIER_1_HITL",
        "requires_hh050": True,
        "summary": "Extended test-time reasoning models for formal verification and multi-step synthesis.",
    },
]

ELEMENTS_BY_SYMBOL: Dict[str, Dict[str, Any]] = {
    el["symbol"]: el for el in PERIODIC_TABLE_ELEMENTS
}

F_BLOCK_SYMBOLS = frozenset(
    el["symbol"] for el in PERIODIC_TABLE_ELEMENTS if el["block"] == "f-Block"
)


def compute_catalog_sha256() -> str:
    """Return a deterministic SHA-256 digest of the canonical 17-element table."""
    canonical = json.dumps(
        {
            "metadata": CATALOG_METADATA,
            "elements": PERIODIC_TABLE_ELEMENTS,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def evaluate_staged_stack(
    symbols: Sequence[str],
    hh050_cleared: bool = False,
) -> Dict[str, Any]:
    """Evaluate HH050 f-Block governance gate and architectural gap diagnostics."""
    normalized: List[str] = []
    unknown: List[str] = []
    for raw in symbols:
        sym = str(raw or "").strip().upper()
        if not sym:
            continue
        if sym not in ELEMENTS_BY_SYMBOL:
            if sym not in unknown:
                unknown.append(sym)
        elif sym not in normalized:
            normalized.append(sym)

    staged = [ELEMENTS_BY_SYMBOL[s] for s in normalized]
    symbol_set = set(normalized)
    f_block_staged = [el["symbol"] for el in staged if el["requires_hh050"]]
    hh050_blocked = bool(f_block_staged) and not hh050_cleared

    warnings: List[Dict[str, str]] = []
    if hh050_blocked:
        warnings.append(
            {
                "code": "HH050_F_BLOCK_LOCKED",
                "severity": "error",
                "message": (
                    f"f-Block elements ({', '.join(f_block_staged)}) require HH050 clearance "
                    "before staging or FastMCP dispatch."
                ),
            }
        )

    if ("AG" in symbol_set or "MA" in symbol_set) and not (
        "GR" in symbol_set and "RT" in symbol_set
    ):
        missing = [s for s in ("GR", "RT") if s not in symbol_set]
        warnings.append(
            {
                "code": "UNGUARDED_AGENT_GAP",
                "severity": "warning",
                "message": (
                    "Autonomous Agent/Multi-Agent stack missing G4 Validation safeguards: "
                    f"add {', '.join(missing)} (Guardrails / Red Teaming)."
                ),
            }
        )

    if "RG" in symbol_set and not ({"IN", "GR"} & symbol_set):
        warnings.append(
            {
                "code": "RAG_VALIDATION_DEFICIT",
                "severity": "warning",
                "message": (
                    "RAG (RG) staged without Interpretability (IN) or Guardrails (GR); "
                    "add G4 citation validation before Tier 4 promotion."
                ),
            }
        )

    has_row3_or_4 = any(el["row"] >= 3 for el in staged)
    has_g4 = any(el["family"] == "G4" for el in staged)
    if staged and not has_g4:
        warnings.append(
            {
                "code": "VALIDATION_DEFICIT_CHECK",
                "severity": "warning",
                "message": (
                    "No G4 Validation element (GR, RT, IN) staged; "
                    "deployment restricted to Tier 2 sandbox."
                ),
            }
        )

    wave_plan = [
        {
            "wave": 1,
            "name": "Wave 1 · Primitives & Grounding",
            "elements": [el["symbol"] for el in staged if el["row"] == 1],
        },
        {
            "wave": 2,
            "name": "Wave 2 · Compositions & Retrieval",
            "elements": [el["symbol"] for el in staged if el["row"] == 2],
        },
        {
            "wave": 3,
            "name": "Wave 3 · Deployment & Orchestration",
            "elements": [el["symbol"] for el in staged if el["row"] == 3],
        },
        {
            "wave": 4,
            "name": "Wave 4 · Emerging & f-Block Synthesis",
            "elements": [el["symbol"] for el in staged if el["row"] == 4],
        },
        {
            "wave": 5,
            "name": "Wave 5 · GA-01 Governance Sign-Off",
            "elements": [el["symbol"] for el in staged if el["family"] == "G4"],
        },
    ]

    return {
        "staged_symbols": normalized,
        "staged_elements": staged,
        "unknown_symbols": unknown,
        "f_block_symbols": f_block_staged,
        "hh050_cleared": hh050_cleared,
        "hh050_gate_status": "LOCKED" if hh050_blocked else "CLEARED",
        "blocked": hh050_blocked,
        "deployment_tier": (
            "Tier 3/4 Production Candidate"
            if (has_row3_or_4 and has_g4 and not hh050_blocked)
            else "Tier 2 Sandboxed Preview"
        ),
        "warnings": warnings,
        "skill_stack_plan": wave_plan,
    }
