---
name: antigravity-workspace-mesh
description: Orchestrate read-first reconnaissance across Google Drive, Docs, Sheets, Gmail, Calendar, and GitHub CLIs while respecting Focus Time schedules and Tier 1 HITL mutation gates.
allowed-tools: gdrive gdocs gsheets gmail gcalendar gh mpl
---

# Antigravity Workspace & GitHub Mesh (`/antigravity-workspace-mesh`)

## Summary

Execute coordinated, read-first multi-surface discovery across `gdrive`, `gdocs`, `gsheets`, `gmail`, `gcalendar`, and `gh` CLIs to harvest prompt/skill specifications, audit cross-surface sync state, and schedule work around Calendar Focus Time blocks.

## When to Use

- Invoke `/antigravity-workspace-mesh` when scanning Google Drive folders, Docs, Sheets, Gmail threads, Calendar schedules, and GitHub repositories for Prompt Library updates or drift.

## Workflow

1. **Verify CLI Authentication Status First**:

```bash
gdrive auth status && gdocs auth status && gsheets auth status && gmail auth status && gcalendar auth status && gh auth status
```

2. **Run Unified Read-Only Mesh Scan**:

```bash
python3 -m mpl scan --online --save
```

3. **Targeted Read-Only Surface Queries**:

```bash
gdrive readonly ls 1d14bTQXAdSNOFgMyEsPsVhh2r9yrZq0X --max 30 --json
gcalendar readonly today --json
gmail readonly search "Master Prompt Library" --max 5
gh pr list -R hockhocking/master-prompt-library --state open --limit 10
```

## Smart Features & Privacy Controls Preflight

Before invoking cross-surface Workspace personalization (e.g., referencing Drive files from Gmail, syncing Gmail events to Calendar, Meet/Voice summaries, or external Maps/Wallet passes), verify the three independent Google Workspace smart-feature controls via `POST /api/v1/smart-features/evaluate`:

1. **Smart features in Gmail, Chat, and Meet** (`gmail_chat_meet`) — app-local Smart Compose and summary cards.
2. **Smart features in Google Workspace** (`google_workspace`) — cross-Workspace intelligence, Calendar event extraction, Meet/Voice transcription, and Google Workspace with Gemini.
3. **Smart features in other Google products** (`other_google_products`) — Maps reservations and Wallet passes (personal accounts only; also gated by Web & App Activity and EU DMA linked services).

**Regional Privacy-by-Default:** All three settings default to **OFF** in the **EEA, United Kingdom, Switzerland, and Japan**; require explicit opt-in consent before activating smart features in those regions. Turning a setting off or deleting Workspace Content & Activity immediately halts future smart-feature processing and improvement use.

## Guardrails

- Always use `readonly` subcommands for discovery; never send emails (`gmail mutate send`), delete files/events, or widen Drive sharing without explicit user instruction.
- Never pipe `gmail` CLI output to `grep` or `awk`; use native Gmail query operators and `--max N` (never `--limit` or `-n`).
- Respect `antigravity_guardian.is_unconsented_workspace_smart_call`: do not assume cross-Workspace or external-product smart features are enabled without verified consent.

## Gotchas

- Pass `--max N` on `gdrive readonly ls` and `--limit N` on `gh` list commands to prevent large listings from flooding context.
- Resolve relative dates into concrete RFC3339 timestamps before querying `gcalendar readonly events` or `freebusy`.
- Calendar, Chat, Drive, Meet, and Voice smart-feature toggles can only be turned on from a web browser.

## Verification

- Confirm `python3 -m mpl scan --online --json` reports `connected: true` across active plugin surfaces and saves `exports/scan_latest.json`.
- Confirm `GET /api/v1/smart-features/policy` returns the verified 3-setting governance matrix and `POST /api/v1/smart-features/evaluate` enforces regional defaults.
