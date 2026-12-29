# Règles pour travailler sur ce dépôt

Ce dépôt pilote le site WordPress escapade-et-voyage.fr (conseils de voyage entre baroudeur et touriste). Lire README.md pour le fonctionnement.

## Ligne éditoriale

- Cible : voyageurs qui veulent les **vrais incontournables** et aussi les coins **hors des sentiers battus**, à prix abordable (hébergements, repas, transports que les habitants utilisent).
- Rubriques : destinations, hors-des-sentiers-battus, voyager-malin, preparer-son-voyage, equipement-voyage (produits, vêtements, accessoires).
- Vouvoiement. Signature : « La rédaction d'Escapade et Voyage ».
- Tout prix, horaire ou formalité est daté et sourcé ; formalités et sécurité renvoient à France Diplomatie.
- Liens d'affiliation : pas avant décision explicite de Valentin ; s'ils arrivent, mention « lien commercial » obligatoire.

## Interdits absolus

- **Ne jamais changer un slug publié** (nom de fichier, champ `slug`, slug de rubrique). Pas de 301, jamais.
- Ne jamais supprimer un fichier de content/ dont l'URL figure dans urls.csv. Ne jamais éditer urls.csv à la main.
- Un doublon se consolide par `canonical_overrides` (config/site.yml), jamais par redirection.

## Écriture

Les sujets viennent de la carte des mots-clés (`config/keywords.yml`, calendrier lisible dans `keywords/calendrier.md`), régénérée chaque mois par `scripts/keyword_map.py` ; l'actualité qui rend un article faux arrive chaque lundi dans `veille/`.

Suivre le skill **`escapade-contenu`** (données SERP et UGC par mot-clé, fact-checking, brief SEO sémantique, rédaction humanisée, maillage) et sa grille `algoproof.md` (`.claude/skills/escapade-contenu/`).

## Données structurées

- Le JSON-LD est généré par le thème (`theme/escapade/inc/schema.php`) : texte sans balises ni entités (`vr_schema_text`), ne pas ajouter de JSON-LD dans les contenus.
- Chaque article a `cover`, `cover_alt` et une ligne dans `content/media/CREDITS.tsv` ; sauf CC0/PDM, l'auteur de la photo est cité dans le texte (avant le premier `##`, jamais dans la FAQ). `validate.py` le bloque pour les articles datés à partir du 09/01/2027.
- `scripts/check_schema.py` contrôle le site en ligne après chaque déploiement et chaque lundi.

## Avant de pousser

- `python scripts/validate.py` sans erreur.
- `python scripts/style_check.py --strict <fichiers modifiés>` sans alerte bloquante.
