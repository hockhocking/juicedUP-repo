---
name: antigravity-workspace-mesh
description: Orchestrate read-first reconnaissance and Tier 1 HITL synchronization across GitHub, Google Drive, Sheets, Docs, Calendar, and Gmail CLIs.
---

# Antigravity Workspace & GitHub Mesh (`/antigravity-workspace-mesh`)

Coordinate multi-surface synchronization across `gh`, `gdrive`, `gsheets`, `gdocs`, `gcalendar`, and `gmail`.

## Workflow
1. Check auth status across all 6 CLIs (`gh`, `gdrive`, `gsheets`, `gdocs`, `gcalendar`, `gmail`).
2. Check Google Docs tabs (`gdocs readonly list-tabs`) and comments before mutating; use tab-scoped updates to preserve collaborative state.
3. Check `gcalendar readonly freebusy` before scheduling solo audit blocks (`--send-updates none`).
4. Use `gmail mutate create-draft --md` for executive sync digests rather than auto-sending emails.
