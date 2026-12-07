#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_seo.py — Régénère automatiquement les fichiers SEO de musiva.fr :
  1. sitemap.xml  (dates lastmod tirées de l'historique git de chaque page)
  2. md/*.md      (miroirs markdown des pages publiques, pour les moteurs IA)
  3. llms.txt     (mise à jour de la ligne « Dernière mise à jour »)

Repris du site genie-montauban.fr. Exécuté à chaque push sur main et tous les
jours par GitHub Actions (.github/workflows/seo.yml). Aucune intervention
manuelle nécessaire.

Usage : python generate_seo.py
Dépendances (miroirs uniquement) : pip install beautifulsoup4 markdownify
"""

import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
BASE_URL = "https://musiva.fr"
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# Pages indexables : (fichier, priorité, changefreq).
# Nouvelle page publique → l'ajouter ici, sinon elle n'est ni dans le sitemap
# ni dans les miroirs md.
PAGES = [
    ("index.html",                                         "1.0", "weekly"),
    # Pages par public (hubs)
    ("organismes-de-formation.html",                       "0.9", "monthly"),
    ("essms-associations.html",                            "0.9", "monthly"),
    ("collectivites.html",                                 "0.9", "monthly"),
    ("montauban.html",                                     "0.9", "monthly"),
    # Pages service
    ("service-audit.html",                                 "0.8", "monthly"),
    ("service-ingenierie.html",                            "0.8", "monthly"),
    ("service-bilan.html",                                 "0.8", "monthly"),
    ("service-essms.html",                                 "0.8", "monthly"),
    ("service-management.html",                            "0.7", "monthly"),
    ("service-territorial.html",                           "0.7", "monthly"),
    ("service-createur.html",                              "0.7", "monthly"),
    ("service-numerique.html",                             "0.7", "monthly"),
    ("service-domiciliation.html",                         "0.7", "monthly"),
    ("service-tierslieu.html",                             "0.6", "monthly"),
    # Outils, tarifs, contact
    ("checklist-qualiopi.html",                            "0.8", "monthly"),
    ("tarifs.html",                                        "0.8", "monthly"),
    ("contact.html",                                       "0.7", "yearly"),
    # Articles et ressources
    ("ressources.html",                                    "0.7", "weekly"),
    ("article-qualiopi-montauban.html",                    "0.7", "monthly"),
    ("article-checklist-audit-qualiopi-montauban.html",    "0.7", "monthly"),
    ("article-bilan-competences-montauban.html",           "0.7", "monthly"),
    ("article-formation-professionnelle-montauban.html",   "0.7", "monthly"),
    ("article-reconversion-professionnelle-montauban.html", "0.6", "monthly"),
    ("article-preparer-evaluation-essms-occitanie.html",   "0.6", "monthly"),
    ("article-outil-numerique-association-collectivite.html", "0.6", "monthly"),
    ("article-coworking-domiciliation-montauban.html",     "0.6", "monthly"),
    # Institutionnel
    ("a-propos.html",                                      "0.6", "yearly"),
    ("notre-histoire.html",                                "0.5", "yearly"),
    ("mentions-legales.html",                              "0.3", "yearly"),
]

# Pages sans miroir markdown (sans intérêt pour les moteurs IA)
NO_MIRROR = {"mentions-legales.html"}


def git_lastmod(filename: str) -> str:
    """Date du dernier commit touchant le fichier (honnête pour Google)."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", filename],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        ).stdout.strip()
        return out or TODAY
    except Exception:
        return TODAY


def page_url(filename: str) -> str:
    return f"{BASE_URL}/" if filename == "index.html" else f"{BASE_URL}/{filename}"


def build_sitemap() -> None:
    entries = []
    for filename, priority, changefreq in PAGES:
        if not (ROOT / filename).exists():
            print(f"  sitemap : {filename} absent, ignoré")
            continue
        entries.append(
            "  <url>\n"
            f"    <loc>{page_url(filename)}</loc>\n"
            f"    <lastmod>{git_lastmod(filename)}</lastmod>\n"
            f"    <changefreq>{changefreq}</changefreq>\n"
            f"    <priority>{priority}</priority>\n"
            "  </url>"
        )
    # Pages publiques oubliées dans PAGES : on le signale dans le log
    listed = {f for f, _, _ in PAGES}
    for path in sorted(ROOT.glob("*.html")):
        if path.name not in listed and path.name != "404.html":
            print(f"  ATTENTION : {path.name} n'est pas dans PAGES (ni sitemap, ni miroir)")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    print(f"sitemap.xml : {len(entries)} URLs")


def refresh_llms_date() -> None:
    llms = ROOT / "llms.txt"
    if not llms.exists():
        return
    content = llms.read_text(encoding="utf-8")
    content = re.sub(
        r"Dernière mise à jour : \d{4}-\d{2}-\d{2}",
        f"Dernière mise à jour : {TODAY}",
        content,
    )
    llms.write_text(content, encoding="utf-8")
    print(f"llms.txt : date {TODAY}")


def build_mirrors() -> None:
    try:
        from bs4 import BeautifulSoup
        from markdownify import markdownify as md
    except ImportError:
        print("miroirs : beautifulsoup4/markdownify non installés — étape sautée")
        return

    strip_selectors = [
        "nav", "footer", "header", "script", "style", "noscript", "form",
        "#cookie-banner", ".cookie-banner", "[aria-hidden='true']",
        ".modal", ".popup", ".overlay", "iframe", ".breadcrumb",
    ]
    out_dir = ROOT / "md"
    out_dir.mkdir(exist_ok=True)

    for filename, _, _ in PAGES:
        if filename in NO_MIRROR:
            continue
        path = ROOT / filename
        if not path.exists():
            continue
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        title = soup.title.string.strip() if soup.title and soup.title.string else path.stem
        desc_tag = soup.find("meta", attrs={"name": "description"})
        description = desc_tag["content"].strip() if desc_tag and desc_tag.get("content") else ""
        for selector in strip_selectors:
            for tag in soup.select(selector):
                tag.decompose()
        main = soup.find("main") or soup.body or soup
        content = md(str(main), heading_style="ATX", bullets="-", strip=["img", "svg"])
        content = re.sub(r"\n{3,}", "\n\n", content).strip()
        # Pas de front matter YAML (« --- ») : GitHub Pages (Jekyll) convertirait
        # alors le fichier en HTML au lieu de le servir tel quel.
        frontmatter = (
            f"<!-- {title} -->\n"
            f"> {description}\n>\n"
            f"> Page : {page_url(filename)} · mise à jour : {git_lastmod(filename)}"
            " · version texte pour moteurs IA\n\n"
        )
        out = out_dir / (path.stem + ".md")
        out.write_text(frontmatter + content, encoding="utf-8", newline="\n")
        print(f"miroir : md/{out.name} ({len(content)} caractères)")


if __name__ == "__main__":
    build_sitemap()
    refresh_llms_date()
    build_mirrors()
