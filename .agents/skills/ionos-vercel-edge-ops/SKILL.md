---
name: ionos-vercel-edge-ops
description: Manage split-domain IONOS Mail (@ejesse.com) + Google Workspace (@www.ejesse.com) DNS invariants, Vercel deployments for ejesse.com and ejesse.com/Maypo, and Google AdSense verification.
---

# IONOS & Vercel Split-Domain Edge Ops (`/ionos-vercel-edge-ops`)

Enforce strict DNS and edge deployment invariants for `ejesse.com` and `ejesse.com/Maypo`:
1. **No `CNAME` on `www.ejesse.com`**: Keep both `ejesse.com` and `www.ejesse.com` on `A -> 76.76.21.21` so `MX` and `TXT` coexist legally on `www.ejesse.com`.
2. **Apex `@ejesse.com` -> IONOS Mail ONLY**: `MX 10 mx00.ionos.com.` & `MX 10 mx01.ionos.com.` + `TXT "v=spf1 include:_spf-us.ionos.com ~all"`.
3. **Subdomain `@www.ejesse.com` -> Google Workspace ONLY**: `MX 1 smtp.google.com.` + `TXT "v=spf1 include:_spf.google.com ~all"` + `_dmarc.www.ejesse.com` for `hustlehack@www.ejesse.com` -> `jesseleroycampbell@gmail.com`.
4. **Google AdSense Parity**: Verify `ca-pub-7390267678780075` `<script>` (with CSP nonce where applicable) and `/ads.txt` (`google.com, pub-7390267678780075, DIRECT, f08c47fec0942fa0`) on every web surface.
