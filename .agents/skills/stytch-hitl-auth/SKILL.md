---
name: stytch-hitl-auth
description: Enforce Stytch Session JWT verification, Connected Apps OAuth RBAC scopes, and GA-01 Tier 1 HITL step-up authorization across FastAPI and web workbenches.
---

# Stytch Identity & Tier 1 HITL Governance (`/stytch-hitl-auth`)

Bind Stytch authentication and Connected Apps RBAC scopes to the 4 canonical Governance Gates:
- `STRICT_CANON_LOCK` -> `stytch:ga01:canon_lock` + MFA verified session (`GA-01`)
- `TIER_1_HITL` -> `stytch:hitl:tier1_approve` (`GA-01` / authorized human operator)
- `TIER_2_POLICY_BOUND` -> `stytch:policy:tier2_execute` (`AA-01` / `BA-01`)
- `TIER_3_AUTONOMOUS` -> `stytch:edge:tier3_read` (read-only `<50ms` edge operations)

## Rules
- Never hardcode `STYTCH_PROJECT_ID` or `STYTCH_SECRET` in source files; load from environment variables.
- Fail closed in `ENVIRONMENT=production` when Stytch credentials are unset; allow deterministic test tokens only when `STYTCH_DEV_FALLBACK=true` in non-production tests.
