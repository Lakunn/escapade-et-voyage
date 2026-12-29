"""Contrôle des données structurées (JSON-LD) sur le site en ligne, pour toutes les URL du sitemap.

Erreur (le workflow échoue) : JSON-LD absent ou illisible, balises HTML ou entités dans un texte,
dateModified antérieure à datePublished, article sans FAQPage visible balisée ou sans champ obligatoire,
page auteur au sitemap. Avertissement : article sans image.
Usage : python scripts/check_schema.py [--base https://escapade-et-voyage.fr]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from common import UA, site_url  # noqa: E402

S = requests.Session()
S.headers["User-Agent"] = UA
REQUIRED = ["headline", "description", "datePublished", "dateModified", "author", "publisher", "mainEntityOfPage"]


def fetch(url: str) -> str:
    for attempt in range(4):
        time.sleep(1.5 if attempt == 0 else 10 * attempt)
        r = S.get(url, timeout=30)
        if r.status_code < 500:
            break
    r.raise_for_status()
    return r.text


def texts(node, key=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from texts(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from texts(v, key)
    elif isinstance(node, str):
        yield key, node


def check_page(page: str) -> tuple[list[str], list[str]]:
    errors, warnings, nodes = [], [], []
    for block in re.findall(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", page, re.S):
        try:
            data = json.loads(block)
        except ValueError:
            errors.append("JSON-LD illisible")
            continue
        nodes += data.get("@graph", [data])
    if not nodes:
        return errors + ["aucune donnée structurée"], warnings
    for key, value in texts(nodes):
        if re.search(r"&#?\w+;", value) and key not in ("url", "item", "image", "@id", "target"):
            errors.append(f"entité HTML dans « {key} »")
        if re.search(r"</?[a-zA-Z][^>]*>", value):
            errors.append(f"balise HTML dans « {key} »")
    by = {n.get("@type"): n for n in nodes if isinstance(n.get("@type"), str)}
    article = by.get("BlogPosting")
    if article:
        errors += [f"BlogPosting sans « {k} »" for k in REQUIRED if not article.get(k)]
        dates = article.get("datePublished"), article.get("dateModified")
        if all(dates) and datetime.fromisoformat(dates[1]) < datetime.fromisoformat(dates[0]):
            errors.append("dateModified antérieure à datePublished")
        if re.search(r'<section[^>]*class="[^"]*\bfaq\b', page) and "FAQPage" not in by:
            errors.append("FAQ visible sans FAQPage")
        if not article.get("image"):
            warnings.append("article sans image")
    return sorted(set(errors)), warnings


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=site_url())
    base = ap.parse_args().base.rstrip("/")
    urls = []
    for sitemap in re.findall(r"<loc>(.*?)</loc>", fetch(base + "/wp-sitemap.xml")):
        urls += re.findall(r"<loc>(.*?)</loc>", fetch(sitemap))
    if not urls:
        sys.exit("✗ sitemap vide")
    failed = 0
    for url in urls:
        errors, warnings = check_page(fetch(url))
        if "/author/" in url:
            errors.append("page auteur présente au sitemap")
        failed += bool(errors)
        for e in errors:
            print(f"✗ {url} : {e}")
        for w in warnings:
            print(f"ATTENTION : {url} : {w}")
    print(f"Données structurées : {len(urls) - failed}/{len(urls)} pages conformes")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
