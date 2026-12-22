#!/usr/bin/env python3
"""Render static HTML fallback bundle (`dist/`) for IONOS Deploy Now / IONOS Apache Webspace.

Produces:
  - dist/index.html        (https://ejesse.com/)
  - dist/Maypo/index.html  (https://ejesse.com/Maypo)
  - dist/maypo/index.html  (https://ejesse.com/maypo)
  - dist/cards/index.html  (https://ejesse.com/cards)
  - dist/ai-elements/index.html (https://ejesse.com/ai-elements)
  - dist/ads.txt           (Google AdSense pub-7390267678780075)
  - dist/.htaccess         (Case-insensitive /Maypo routing + HTTPS redirect on IONOS)
"""

from __future__ import annotations

from pathlib import Path
import shutil
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
for candidate in (str(REPO_ROOT), str(REPO_ROOT / "backend")):
    if candidate not in sys.path:
        sys.path.insert(0, candidate)

from fastapi.testclient import TestClient  # noqa: E402
from backend.app import app  # noqa: E402


def build_static_bundle(out_dir: Path | None = None) -> Path:
    dist = out_dir or (REPO_ROOT / "dist")
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True, exist_ok=True)

    client = TestClient(app)
    routes = {
        "/": dist / "index.html",
        "/Maypo": dist / "Maypo" / "index.html",
        "/maypo": dist / "maypo" / "index.html",
        "/cards": dist / "cards" / "index.html",
        "/ai-elements": dist / "ai-elements" / "index.html",
        "/studio": dist / "studio" / "index.html",
        "/ads.txt": dist / "ads.txt",
        "/robots.txt": dist / "robots.txt",
        "/sitemap.xml": dist / "sitemap.xml",
    }

    for route, target in routes.items():
        res = client.get(route)
        if res.status_code != 200:
            raise RuntimeError(f"Static build failed on {route}: HTTP {res.status_code}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(res.content)

    shutil.copytree(REPO_ROOT / "backend" / "static", dist / "static", dirs_exist_ok=True)

    htaccess = (
        "RewriteEngine On\n"
        "RewriteCond %{HTTP_HOST} ^www\\.ejesse\\.com$ [NC]\n"
        "RewriteRule ^(.*)$ https://ejesse.com/$1 [L,R=301]\n"
        "RewriteRule ^maypo/?$ /Maypo/index.html [NC,L]\n"
    )
    (dist / ".htaccess").write_text(htaccess, encoding="utf-8")
    return dist


if __name__ == "__main__":
    built = build_static_bundle()
    print(f"Built IONOS static bundle at {built}")
