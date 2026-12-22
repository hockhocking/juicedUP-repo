---
name: ecosystem-ops-orchestrator
description: Orchestrate multi-domain ecosystem operations, technical workflows, masterlist data validation, and automation pipelines across Google Drive, Google Workspace, Google AI Studio, and developer toolchains. Use when executing ecosystem consolidation roadmaps, syncing masterlist schemas across Google Sheets and JSON/SQL databases, managing AI Studio applets and prompt registries, activating Apps Script triggers, or enforcing security governance.
allowed-tools: drive docs_agent sheets_agent vm_shell schedules
---
# Ecosystem Operations Orchestrator

A comprehensive framework to execute multi-domain ecosystem operations, align database DDLs with Google Sheets masterlists, govern Google AI Studio prompt engineering repositories, manage Apps Script automation lifecycles, and enforce Triple-Lock security and ISO governance standards.

## When to Use

Use this skill when:

- Executing multi-domain ecosystem consolidation and modernization roadmaps.
- Reconciling diverging masterlist spreadsheets into single sources of truth.
- Synchronizing PostgreSQL schemas, JSON-LD entity graphs, and Google Sheets validation rules.
- Organizing, tagging, and lifecycle-managing AI Studio applets, custom Gems, and prompt logs.
- Activating and scheduling Google Apps Script triggers, webhook integrations, and CI/CD pipelines.
- Auditing external sharing permissions and embedding ISO/IEC 42001, 23894, and 27001 AI governance standards into PRDs.

## Core Operational Domains

The ecosystem is structured across 8 interlocking domains:

1. **Domain I: Folder Architecture & Taxonomy**: Enforces 5-tier root taxonomy and partitioned technical folders.
2. **Domain II: File Naming & Metadata Governance**: Enforces `[DOMAIN]_[TYPE]_[PROJECT]_[VERSION]` format.
3. **Domain III: Deduplication & Cleanup**: Purges multi-version copy sprawl, binary redundancy, and failed scan logs.
4. **Domain IV: AI Studio & Prompt Management**: Organizes applets, isolates cold storage chat logs, and syncs custom Gems.
5. **Domain V: Sheets, Databases & Masterlists**: Reconciles card catalogs, validates schema DDLs, and populates data vaults.
6. **Domain VI: Automation & Developer Toolchains**: Activates scheduled GAS triggers, unifies FastMCP reverse proxies, and integrates design tokens.
7. **Domain VII: Security & Version Control**: Enforces Triple-Lock security gates, ISO compliance manifests, and file access audits.
8. **Domain VIII: Knowledge Management & Operating Cadence**: Deploys `00_MASTER_INDEX.md`, color-coding, star tags, and the 48-hour sprint cadence.

## Key Workflows

### 1. Masterlist Reconciliation & Schema Alignment

1. Compare competing spreadsheet versions (e.g. prompt lists, card manifests, skill catalogs) against database DDLs.
2. Formulate a canonical schema with strict data validation rules, dropdown ranges, and formula protections.
3. Validate JSON schemas using automated CLI validation tooling before synchronizing with PostgreSQL or Sheet schemas.

### 2. AI Studio & Prompt Governance

1. Partition applets into `/Applets_Production` (stable live services) and `/Applets_Prototypes` (experimental builds).
2. Prune redundant "Copy of Copy" applets.
3. Offload raw prompt session logs exceeding 5MB to cold storage folders to optimize search indexing performance.
4. Standardize prompt headers using the format: `[ID: UniqueName] | [Brand: Target] | [Version: 1.0]`.

### 3. Developer Toolchain & Automation Lifecycle

1. Enable automated Apps Script time-driven triggers for daily milestone rollups and webhook broadcasts.
2. Consolidate disparate Nginx reverse proxy configs for FastMCP and Model Context Protocol servers into unified version-controlled configs with SSE streaming support.
3. Deploy dynamic lead scoring endpoints and verify routing rules.

### 4. Security, Access Governance & ISO Compliance

1. Enforce Triple-Lock Security:
   - Tier 1: Human Gate (manual approval for write/delete operations).
   - Tier 2: Watcher Interdiction (automated anomaly detection and pattern matching).
   - Tier 3: Air-Gap State Capture (isolated emergency containment and snapshot recovery).
2. Embed ISO/IEC 42001 (AI Management System), 23894 (AI Risk Management), and 27001 (Information Security) sections into PRDs.
3. Audit external sharing permissions and remove stale public links on proprietary assets.

## Execution Steps

### Step 1: Pre-Execution State Verification

1. Catalog current Drive assets, active Apps Script projects, and Google Sheet schemas.
2. Confirm backup snapshots in `05_Archive_And_Backups` prior to executing destructive purges or migrations.

### Step 2: Staged Rollout

1. Execute directory migration and file renaming (Domains I and II).
2. Execute deduplication and format reconciliation (Domain III).
3. Reorganize AI Studio prompt directories and cold storage offloading (Domain IV).
4. Unify masterlist spreadsheets and validate database schemas (Domain V).
5. Activate automation triggers and consolidate developer toolchain scripts (Domain VI).
6. Apply security permissions, resolve org collaborations, and embed ISO guidelines (Domain VII).
7. Generate `00_MASTER_INDEX.md` and establish daily/weekly operational cadences (Domain VIII).

### Step 3: Post-Execution Verification & Health Check

1. Validate file accessibility in new folder destinations.
2. Test Apps Script triggers and webhook endpoints.
3. Confirm integrity of canonical masterlist spreadsheets.
