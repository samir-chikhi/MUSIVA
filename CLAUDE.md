# MUSIVA — site musiva.fr

Site vitrine de MUSIVA (SASU, anciennement CCFA), cabinet de conseil, formation
et préparation Qualiopi/ESSMS au 12 rue du Génie, 82000 Montauban.
HTML/CSS/JS statique, **pas de build**. Servi par **GitHub Pages depuis la
branche `main`** (repo `samir-chikhi/MUSIVA`, domaine `musiva.fr`).

Samir n'est pas développeur : privilégier les explications claires et les
procédures pas-à-pas quand une action lui revient.

## Déploiement

- Tout push sur `main` publie le site (Pages, mode « depuis la branche »).
- `.github/workflows/seo.yml` tourne à chaque push et chaque jour à 5h41 UTC :
  lance `python generate_seo.py` (régénère `sitemap.xml`, `llms.txt`, `md/*`),
  committe via github-actions[bot], puis prévient IndexNow (Bing, Yandex…).
  → **toujours `git fetch` + rebase avant un push** (le bot committe sur `main`).
- `generate_seo.py` : la liste `PAGES` pilote le sitemap ET les miroirs md.
  **Nouvelle page publique → l'ajouter à `PAGES`**, sinon elle n'est ni dans le
  sitemap ni dans `md/` (le workflow l'écrit en « ATTENTION » dans son journal).
- `_config.yml` : Jekyll ne publie pas `CLAUDE.md`, `README.md`,
  `generate_seo.py`, ni les dossiers `_seo/`, `.claude/`, `.github/`.
  Ne pas ajouter de `.nojekyll` (ça publierait `_seo/`). Les miroirs `md/*.md`
  n'ont pas de front matter `---` pour rester servis tels quels.
- Clé IndexNow : `ba733d2a45ee4019a108fa63b10392d4.txt` à la racine (publique, voulue).

## Points de vigilance (fond)

- **ESSMS** : MUSIVA vend la **préparation** à l'évaluation, jamais
  « l'évaluation ESSMS » : celle-ci est réservée aux organismes accrédités
  COFRAC (décret n° 2022-742). Samir évalue pour un organisme accrédité
  (INTEAM) ; il n'évalue jamais une structure que MUSIVA a accompagnée.
- **Audits Qualiopi** : Samir audite pour QOANIX ; MUSIVA vend l'audit blanc et
  l'accompagnement, pas l'audit de certification.
- **Coworking** : le coworking, les bureaux et les salles se réservent sur
  genie-montauban.fr. musiva.fr ne vise pas la requête « coworking Montauban »
  (elle appartient à genie-montauban.fr/coworking-nomade.html) et renvoie vers le Génie.
- **Domiciliation** : agrément préfectoral pas encore obtenu → pas de vente
  ferme, liste d'attente.
- Coordonnées : 06 51 50 97 18, contact@musiva.fr. NDA : 76 82 01423 82.
  SIRET 943 861 989 00011.

## Équipe SEO : règles communes

**Toute question SEO / référencement → lancer d'office le skill `equipe-seo`**
(`.claude/skills/equipe-seo/`, 10 départements, repris de genie-montauban.fr).
Dans ce dépôt, le dossier de travail s'appelle **`_seo/`** (et non `seo/`) :
le tiret bas le garde hors du site publié. Ordre : dép. 1-2-3, puis 4-5-6 page
par page, puis 7-8-9, et le 10 chaque mois.

Mon site : https://musiva.fr
Ce que je vends, à qui : préparation et audit blanc Qualiopi, ingénierie de
formation, bilan de compétences, préparation à l'évaluation ESSMS, conseil aux
collectivités et associations, applications métier, pour organismes de
formation, ESSMS, associations, collectivités, TPE et personnes en reconversion.
Ma zone : Montauban, Tarn-et-Garonne, Occitanie (et à distance partout en France).

Règles de toute l'équipe :
- Une requête, une page. Avant de proposer une page, vérifier qu'elle n'existe
  pas déjà, **y compris sur genie-montauban.fr** (pas de concurrence entre nos deux sites).
- Le top 3 Google décide du type de page (article, page service, page produit, comparatif).
- Une requête sans client derrière n'est pas une priorité, même avec du volume.
- Chaque page cible reçoit au moins 3 à 5 liens internes, dans le texte, avec l'ancre exacte.
- Une page modifiée se juge à 90 jours, jamais avant.
- Aucun chiffre, aucune position, aucun volume qui ne vienne des données que je fournis.
- Rien n'est publié sans ma validation.
- Toute modification en ligne → une ligne datée dans `_seo/journal.md`.
