"""JuicedUP Edge Ops Controller: Split-Domain IONOS DNS & Vercel Production Cutover.

Enforces three non-negotiable mail and web DNS invariants for `ejesse.com`:
  1. NO CNAME on `www.ejesse.com`: Both `ejesse.com` and `www.ejesse.com` use `A -> 76.76.21.21`
     so `www.ejesse.com` legally retains its own `MX` and `TXT` records under RFC 2181.
  2. Apex `@ejesse.com` -> IONOS Mail ONLY:
     - `ejesse.com IN MX 10 mx00.ionos.com.` & `10 mx01.ionos.com.`
     - `ejesse.com IN TXT "v=spf1 include:_spf-us.ionos.com ~all"`
     - Deletes any mistaken `*.google.com` MX records from apex `ejesse.com` while preserving
       existing `google-site-verification=...` TXT records.
  3. Subdomain `@www.ejesse.com` (`hustlehack@www.ejesse.com` -> `jesseleroycampbell@gmail.com`)
     -> Google Workspace ONLY (never IONOS!):
     - `www.ejesse.com IN MX 1 smtp.google.com.`
     - `www.ejesse.com IN TXT "v=spf1 include:_spf.google.com ~all"`
     - `_dmarc.www.ejesse.com IN TXT "v=DMARC1; p=none; rua=mailto:jesseleroycampbell@gmail.com"`
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional
import urllib.error
import urllib.request

VERCEL_ANYCAST_IP = "76.76.21.21"
APEX_DOMAIN = "ejesse.com"
WWW_DOMAIN = "www.ejesse.com"
DMARC_WWW_DOMAIN = "_dmarc.www.ejesse.com"

IONOS_MX_HOSTS = ("mx00.ionos.com", "mx01.ionos.com")
APEX_IONOS_SPF = "v=spf1 include:_spf-us.ionos.com ~all"

GOOGLE_WWW_MX_HOST = "smtp.google.com"
WWW_GOOGLE_SPF = "v=spf1 include:_spf.google.com ~all"
WWW_GOOGLE_DMARC = "v=DMARC1; p=none; rua=mailto:jesseleroycampbell@gmail.com"


class SplitMailInvariantError(ValueError):
    """Raised when a proposed DNS record set violates split-domain IONOS vs Google mail isolation."""


def validate_dns_record_set(records: List[Dict[str, Any]]) -> None:
    """Validate a complete set of DNS records against all 3 split-domain invariants."""
    for rec in records:
        name = str(rec.get("name", "")).strip().rstrip(".").lower()
        rtype = str(rec.get("type", "")).strip().upper()
        content = str(rec.get("content", "")).strip().rstrip(".").lower()

        if name == WWW_DOMAIN and rtype == "CNAME":
            raise SplitMailInvariantError(
                "INVARIANT VIOLATION: CNAME on www.ejesse.com is forbidden because it strips MX/TXT records."
            )
        if name == APEX_DOMAIN and rtype == "MX" and ("google.com" in content or "googlemail.com" in content):
            raise SplitMailInvariantError(
                f"INVARIANT VIOLATION: Apex @ejesse.com mail must stay at IONOS; found Google MX '{content}'."
            )
        if name == WWW_DOMAIN and rtype == "MX" and "ionos.com" in content:
            raise SplitMailInvariantError(
                f"INVARIANT VIOLATION: Subdomain @www.ejesse.com mail must stay on Google Workspace; found IONOS MX '{content}'."
            )


def plan_split_domain_dns_repair(existing_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute idempotent delete + upsert operations to repair the ejesse.com IONOS DNS zone."""
    to_delete: List[Dict[str, Any]] = []
    preserved: List[Dict[str, Any]] = []

    for rec in existing_records:
        name = str(rec.get("name", "")).strip().rstrip(".").lower()
        rtype = str(rec.get("type", "")).strip().upper()
        content_raw = str(rec.get("content", "")).strip().strip('"')
        content_low = content_raw.rstrip(".").lower()

        # 1. Remove any CNAME on www.ejesse.com
        if name == WWW_DOMAIN and rtype == "CNAME":
            to_delete.append(rec)
            continue

        # 2. Remove Google MX or old combined SPF on apex ejesse.com (keep google-site-verification TXT!)
        if name == APEX_DOMAIN and rtype == "MX":
            if content_low not in IONOS_MX_HOSTS:
                to_delete.append(rec)
                continue
        if name == APEX_DOMAIN and rtype == "TXT" and content_low.startswith("v=spf1"):
            if content_raw != APEX_IONOS_SPF:
                to_delete.append(rec)
                continue

        # 3. Remove any IONOS or non-smtp.google.com MX on www.ejesse.com
        if name == WWW_DOMAIN and rtype == "MX":
            if content_low != GOOGLE_WWW_MX_HOST:
                to_delete.append(rec)
                continue
        if name == WWW_DOMAIN and rtype == "TXT" and content_low.startswith("v=spf1"):
            if content_raw != WWW_GOOGLE_SPF:
                to_delete.append(rec)
                continue

        preserved.append(rec)

    desired_records: List[Dict[str, Any]] = [
        {"name": APEX_DOMAIN, "type": "A", "content": VERCEL_ANYCAST_IP, "ttl": 300},
        {"name": APEX_DOMAIN, "type": "MX", "content": "mx00.ionos.com", "prio": 10, "ttl": 3600},
        {"name": APEX_DOMAIN, "type": "MX", "content": "mx01.ionos.com", "prio": 10, "ttl": 3600},
        {"name": APEX_DOMAIN, "type": "TXT", "content": APEX_IONOS_SPF, "ttl": 3600},
        {"name": WWW_DOMAIN, "type": "A", "content": VERCEL_ANYCAST_IP, "ttl": 300},
        {"name": WWW_DOMAIN, "type": "MX", "content": "smtp.google.com", "prio": 1, "ttl": 3600},
        {"name": WWW_DOMAIN, "type": "TXT", "content": WWW_GOOGLE_SPF, "ttl": 3600},
        {"name": DMARC_WWW_DOMAIN, "type": "TXT", "content": WWW_GOOGLE_DMARC, "ttl": 3600},
    ]

    def _sig(r: Dict[str, Any]) -> tuple:
        return (
            str(r.get("name", "")).strip().rstrip(".").lower(),
            str(r.get("type", "")).strip().upper(),
            str(r.get("content", "")).strip().strip('"').rstrip(".").lower(),
        )

    preserved_sigs = {_sig(r) for r in preserved}
    to_create = [d for d in desired_records if _sig(d) not in preserved_sigs]

    final_state = preserved + to_create
    validate_dns_record_set(final_state)

    return {
        "domain": APEX_DOMAIN,
        "invariants_verified": True,
        "delete_count": len(to_delete),
        "create_count": len(to_create),
        "records_to_delete": to_delete,
        "records_to_create": to_create,
        "target_summary": {
            "apex_web": f"{APEX_DOMAIN} A {VERCEL_ANYCAST_IP}",
            "apex_mail": "IONOS ONLY (10 mx00.ionos.com, 10 mx01.ionos.com + _spf-us.ionos.com)",
            "www_web": f"{WWW_DOMAIN} A {VERCEL_ANYCAST_IP} (NO CNAME)",
            "www_mail": "GOOGLE WORKSPACE ONLY (1 smtp.google.com + _spf.google.com + _dmarc.www -> jesseleroycampbell@gmail.com)",
        },
    }


class IonosClient:
    """IONOS Cloud DNS v1 REST client (`https://api.hosting.ionos.com/dns/v1`)."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = (api_key if api_key is not None else os.getenv("IONOS_API_KEY", "")).strip()
        self.base_url = "https://api.hosting.ionos.com/dns/v1"

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def _request(self, method: str, path: str, data: Optional[Any] = None) -> Any:
        if not self.configured:
            raise RuntimeError("IONOS_API_KEY is not configured")
        payload = json.dumps(data).encode("utf-8") if data is not None else None
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=payload,
            headers={
                "X-API-Key": self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "juicedUP-EdgeOps/2026.16.4",
            },
            method=method,
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    def list_zones(self) -> List[Dict[str, Any]]:
        res = self._request("GET", "/zones")
        return res if isinstance(res, list) else res.get("zones", [])

    def get_zone(self, zone_id: str) -> Dict[str, Any]:
        return self._request("GET", f"/zones/{zone_id}")

    def apply_ejesse_split_mail_repair(self, dry_run: bool = False) -> Dict[str, Any]:
        zones = self.list_zones()
        zone = next((z for z in zones if str(z.get("name", "")).lower() == APEX_DOMAIN), None)
        if not zone:
            raise RuntimeError(f"Zone '{APEX_DOMAIN}' not found in IONOS DNS account")
        zone_id = zone["id"]
        zone_detail = self.get_zone(zone_id)
        existing = zone_detail.get("records", [])
        plan = plan_split_domain_dns_repair(existing)
        if dry_run:
            return {"applied": False, "dry_run": True, "zone_id": zone_id, "plan": plan}

        for rec in plan["records_to_delete"]:
            rec_id = rec.get("id")
            if rec_id:
                self._request("DELETE", f"/zones/{zone_id}/records/{rec_id}")

        if plan["records_to_create"]:
            self._request("POST", f"/zones/{zone_id}/records", plan["records_to_create"])

        return {"applied": True, "dry_run": False, "zone_id": zone_id, "plan": plan}


class VercelClient:
    """Vercel REST API client (`https://api.vercel.com`)."""

    def __init__(self, token: Optional[str] = None, team_id: Optional[str] = None):
        self.token = (token if token is not None else os.getenv("VERCEL_TOKEN", "")).strip()
        self.team_id = (team_id if team_id is not None else os.getenv("VERCEL_ORG_ID", "")).strip()
        self.base_url = "https://api.vercel.com"

    @property
    def configured(self) -> bool:
        return bool(self.token)

    def _url(self, path: str) -> str:
        url = f"{self.base_url}{path}"
        if self.team_id:
            sep = "&" if "?" in url else "?"
            url = f"{url}{sep}teamId={self.team_id}"
        return url

    def _request(self, method: str, path: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.configured:
            raise RuntimeError("VERCEL_TOKEN is not configured")
        payload = json.dumps(data).encode("utf-8") if data is not None else None
        req = urllib.request.Request(
            self._url(path),
            data=payload,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
                "User-Agent": "juicedUP-EdgeOps/2026.16.4",
            },
            method=method,
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {}

    def check_token_valid(self) -> Dict[str, Any]:
        if not self.configured:
            return {"configured": False, "valid": False}
        try:
            res = self._request("GET", "/v2/user")
            return {
                "configured": True,
                "valid": True,
                "username": (res.get("user") or {}).get("username", ""),
            }
        except urllib.error.HTTPError as exc:
            return {"configured": True, "valid": False, "http_status": exc.code}
        except Exception:
            return {"configured": True, "valid": False}
