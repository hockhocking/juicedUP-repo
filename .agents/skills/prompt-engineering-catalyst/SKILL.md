---
name: prompt-engineering-catalyst
description: Master prompt engineering catalyst, Gemini Gem architect, Claude-to-Gemini transpiler, Drive skill call number classifier, and systems architecture data integrity reviewer. Use when authoring, auditing, or refactoring AI system prompts (CO-STAR, CRTSE, Zero-Trust XML), designing Gemini Gems, transpiling Claude skills to Gemini Spark, assigning Drive skill call numbers, scaffolding new custom skills, or conducting three-tier architecture reviews.
allowed-tools: drive vm_shell skills default_api
---
# Prompt Engineering & System Architecture Catalyst

A master framework for authoring, auditing, transpiling, classifying, and governing enterprise-grade AI system prompts, Google Gemini Gems, custom skill architectures, and JSON/DAG data integrity reviews.

## Summary

This skill consolidates prompt deconstruction (CO-STAR, CRTSE, Zero-Trust XML), Claude-to-Gemini Spark transpilation, Gemini Gem ecosystem optimization, Google Workspace generative cheat sheets, automated skill scaffolding and linting, 5-tier Drive Call Number classification, and three-tier JSON/DAG architectural reviews into a unified engineering engine.

## When to Use

Use this skill when:

- Auditing, deconstructing, and upgrading basic prompts into enterprise system prompts.
- Transpiling Claude `SKILL.md` instruction files and MCP configurations for Gemini Spark and Google Workspace.
- Architecting and optimizing Google Gemini Gem system instructions (Master Gems vs. Micro-Gems) and validation gates.
- Designing structured task execution routines and automation blueprints for Gemini Spark.
- Assigning standardized alphanumeric Call Numbers (`[TIER].[DOMAIN]-[CAT]-[SEQ]`) and synchronizing prompt catalogs with Google Drive spreadsheets.
- Scaffolding, linting, and pruning bloat from new or existing custom skills and Gems.
- Conducting three-tier architectural and data integrity reviews on agent orchestration manifests, JSON schemas, and distributed DAG fleets.

## Core Engineering Modules

### 1. Enterprise System Prompt Architecture (CO-STAR & Zero-Trust XML)
- **CO-STAR Framework**: Context, Objective, Style, Tone, Audience, Response formatting.
- **CRTSE Framework**: Context, Role, Task, Standards, Examples.
- **Zero-Trust XML Tagging**: Enclose operational logic, safety guardrails, input payloads, and output constraints within distinct semantic tags (`<context>`, `<guidelines>`, `<execution_steps>`, `<constraints>`).
- **Structural Noun & Execution Verb Calibration**: Deploy high-utility operational verbs (*Synthesize*, *Parse*, *Scrutinize*, *Correlate*, *Transpile*, *Distill*) and avoid degraded filler commands (e.g., replace \"think step by step\" with explicit procedural steps).

### 2. Claude-to-Gemini Spark Transpiler
- **Tool/API Normalization**: Transpile Claude tool definitions and function signatures to Google Workspace tool declarations (`gmail`, `drive`, `docs_agent`, `sheets_agent`, `calendar`).
- **Context & Variable Formatting**: Convert Anthropic-specific prompt parameters into Gemini Spark format.
- **Markdown & Frontmatter Standard**: Validate `name`, `description`, and `allowed-tools` YAML blocks.

### 3. Gemini Gem & Workspace Workflow Architecture
- **Master Gem vs. Micro-Gem Design**: Structure focused, single-purpose Gems with unambiguous activation boundaries.
- **Workspace Tool Grounding**: Embed explicit requirements to extract and format clickable URLs `[Title](URL)` from tool output metadata.
- **Prompt Reference Sheets**: Provide app-specific generative recipes across Docs, Gmail, Sheets, and Slides.

### 4. Alphanumeric Skill Call Number Classification
- **Syntax**: `[TIER_CODE].[DOMAIN_CODE]-[CATEGORY_CODE]-[SEQUENCE_ID]`
  - *Tier Codes:* `01` (Ecosystem Core), `02` (Product/Eng), `03` (Prompts/Gems), `04` (Media/Assets), `05` (Ops/Growth/Archive).
  - *Domain Codes:* `ECO`, `PROD`, `GENAI`, `MEDIA`, `OPS`, `WS`, `HH`.
- **Tracker Synchronization**: Maintain parity with the [AI Skills Catalog & Tracker](https://docs.google.com/spreadsheets/d/1RoNgEX_SurQFcsSL15dzgqz1sUM2up2eqNjIeHbGOYw/edit) in Google Drive.

### 5. Systems Architecture & Data Integrity Review Protocol
- **Tier 1 (Standards & Schema Integrity)**: Check against ISO/IEC 21778 (RFC 8259), verify delimiter balance, enforce `snake_case`, and decouple packed string primitives (`"8_Parallel_Agents"` -> `concurrency_limit: 8`).
- **Tier 2 (Protocols & DAG Topologies)**: Replace role strings with explicit `agent_id` Directed Acyclic Graphs (`depends_on: ["agent_arch_01"]`), configure debounced webhooks, and isolate shared KV cache namespaces (`namespace`, `version`, `ttl_seconds`).
- **Tier 3 (Generative & Memory Governance)**: Set explicit token budgets, vector dimensions (`dimensions: 768`, `similarity_metric: "cosine"`), and zero-trust memory scoping masks.

## Gotchas

- **Over-Constraining Logic**: Avoid rigid \"never/always\" chains when context-dependent reasoning is required.
- **Unversioned Shared Caches**: Always version KV cache keys to prevent draft/target speculative decoding collisions.
- **Ambiguous Tool Namespaces**: Ensure `allowed-tools` specifies exact tool names matching environment declarations.
