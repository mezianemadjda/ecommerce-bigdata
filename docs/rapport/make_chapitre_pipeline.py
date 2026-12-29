"""T25 - Génère le chapitre « Architecture et pipeline de données ».

Usage : python docs/rapport/make_chapitre_pipeline.py          (après le pipeline)
        python docs/rapport/make_chapitre_pipeline.py --test   (chiffres de test signalés)
Les volumes sont lus dans data/stats/*.json.
"""
import json
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
DATA = Path(os.getenv("DATA_DIR", HERE.parent.parent / "data"))
TEST = "--test" in sys.argv


def stats(name):
    f = DATA / "stats" / f"{name}.json"
    if not f.exists():
        sys.exit(f"Fichier manquant : {f}. Lancer d'abord le pipeline.")
    return json.loads(f.read_text(encoding="utf-8"))


def n(x):
    return f"{x:,}".replace(",", " ")


def diagram():
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    def box(x, y, text):
        ax.add_patch(plt.Rectangle((x, y), 1.9, 0.85, fc="#eef2ff", ec="#4f46e5", lw=1.3))
        ax.text(x + .95, y + .425, text, ha="center", va="center", fontsize=9)

    def arrow(a, b):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color="#333", lw=1.2))

    box(0.1, 3.5, "Boutique\n(React)")
    box(2.45, 3.5, "API\n(FastAPI)")
    box(4.8, 3.5, "Événements\nJSON Lines")
    box(0.1, 1.9, "Jeu public\n(CSV)")
    box(2.45, 1.9, "Échantillon\n(Parquet)")
    box(4.8, 1.9, "Lac Parquet\nnettoyé")
    box(7.0, 1.9, "Analyses Spark\nKPI, RFM, ALS")
    box(7.0, 0.3, "PostgreSQL")
    box(4.8, 0.3, "Tableau de bord\net recommandations")
    arrow((2.0, 3.92), (2.45, 3.92))
    arrow((4.35, 3.92), (4.8, 3.92))
    arrow((5.75, 3.5), (5.75, 2.75))
    ax.text(5.85, 3.1, "ingestion", fontsize=8)
    arrow((2.0, 2.32), (2.45, 2.32))
    arrow((4.35, 2.32), (4.8, 2.32))
    ax.text(4.58, 2.45, "ETL", fontsize=8, ha="center")
    arrow((6.7, 2.32), (7.0, 2.32))
    arrow((7.95, 1.9), (7.95, 1.15))
    arrow((7.0, 0.72), (6.7, 0.72))
    path = HERE / "architecture.png"
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


sample, etl, app = stats("sample"), stats("etl"), stats("ingest_app")

doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.left_margin = section.right_margin = section.top_margin = section.bottom_margin = Cm(2.2)
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)
H, P = doc.add_heading, doc.add_paragraph


def table(head, rows):
    t = doc.add_table(rows=1, cols=len(head), style="Light Grid Accent 1")
    for cell, value in zip(t.rows[0].cells, head):
        cell.text = value
    for row in rows:
        for cell, value in zip(t.add_row().cells, row):
            cell.text = str(value)
    P()


def bullets(items):
    for item in items:
        P(item, style="List Bullet")


H("Architecture et pipeline de données", 1)
if TEST:
    run = P().add_run("BROUILLON : les volumes viennent de données de test générées. "
                      "À régénérer après exécution sur le jeu public.")
    run.bold, run.font.color.rgb = True, RGBColor(0xC0, 0, 0)

H("1. Vue d'ensemble", 2)
P("La plateforme suit la chaîne collecter, traiter, analyser, agir. Deux sources alimentent un même lac de "
  "données : un jeu public d'historique de navigation et les événements produits par la boutique. Spark "
  "nettoie ces données et les enregistre au format Parquet. Les analyses lisent ce lac et peuvent écrire "
  "leurs résultats dans PostgreSQL, pour le tableau de bord et les recommandations.")
doc.add_picture(str(diagram()), width=Cm(16.2))
P("Figure : architecture cible et flux de données", style="Caption")
table(["Composant", "Technologie", "Rôle"], [
    ("Boutique", "React, Vite", "Produit les événements de navigation et d'achat"),
    ("API", "FastAPI", "Valide les événements et les écrit en JSON Lines (version provisoire)"),
    ("Traitement", "PySpark", "Échantillonnage, ETL, ingestion, analyses"),
    ("Lac", "Parquet", "Stockage en colonnes, partitionné"),
    ("Base", "PostgreSQL 16", "Tables analytiques"),
    ("Environnement", "Docker Compose", "Même pile pour toute l'équipe")])

H("2. Sources de données", 2)
P("La source principale est le jeu public « eCommerce behavior data from multi category store » (Kaggle, "
  "M. Kechinov, plateforme REES46). Un mois de données est utilisé. La seconde source est la boutique du "
  "projet, dont les prix et les identifiants de produits sont fictifs.")

H("3. Schéma des événements", 2)
table(["Champ envoyé", "Type", "Remarque"], [
    ("event_type", "texte", "view, add_to_cart ou purchase"),
    ("user_id", "texte ou null", "null pour un visiteur anonyme"),
    ("session_id", "texte", "identifie la visite"),
    ("product_id", "texte", "obligatoire"),
    ("quantity", "entier", "au moins 1"),
    ("price", "décimal", "prix unitaire, strictement positif"),
    ("order_id", "texte ou null", "obligatoire pour un achat"),
    ("timestamp", "date ISO 8601", "en UTC")])
P("Dans le lac, les noms sont alignés sur le jeu public : timestamp devient event_time, session_id devient "
  "user_session et add_to_cart devient cart. Une colonne source distingue public et app.")

H("4. Traitements", 2)
H("4.1 Échantillonnage", 3)
P(f"Pour tenir sur un ordinateur de 8 Go, {sample['pourcentage_utilisateurs']} % des utilisateurs sont "
  "conservés, par une fonction de hachage sur user_id. Chaque utilisateur retenu garde tout son historique, "
  "ce qui préserve les parcours d'achat, et le tirage est reproductible.")
H("4.2 ETL du jeu public", 3)
bullets(["Conversion des dates en UTC et des prix en nombres.",
         "Rejet des dates invalides, des types autres que view, cart et purchase, des produits manquants "
         "et des prix nuls ou invalides.",
         "Suppression des lignes exactement identiques.",
         "Écriture en Parquet, partitionné par source puis par jour."])
H("4.3 Ingestion des événements de la boutique", 3)
P("Les fichiers JSON Lines sont relus en entier à chaque exécution et la partition source=app est "
  "reconstruite. Relancer le script ne crée donc pas de doublons. Les lignes invalides sont conservées à "
  "part avec la raison du rejet.")

H("5. Volumes observés", 2)
table(["Étape", "Lignes"], [
    ("Fichier source", n(sample["lignes_fichier"])),
    ("Après échantillonnage", n(sample["lignes_echantillon"])),
    ("Rejetées par l'ETL", n(sum(etl["rejets"].values()))),
    ("Doublons retirés", n(etl["doublons_retires"])),
    ("Écrites dans le lac (public)", n(etl["lignes_ecrites"])),
    ("Événements boutique lus", n(app["lignes_lues"])),
    ("Événements boutique écrits", n(app["lignes_ecrites"]))])
reasons = {**etl["rejets"]}
if reasons:
    P("Détail des rejets de l'ETL : " + ", ".join(f"{k.replace('_', ' ')} ({n(v)})" for k, v in reasons.items()) + ".")
P(f"Le lac public couvre {etl['jours']} jours.")

H("6. Environnement et exécution", 2)
P("Docker Compose décrit trois services : PostgreSQL, un conteneur Spark avec Java et Python, et l'API. "
  "La commande docker compose up -d --build les démarre. Le script run_pipeline.sh enchaîne ensuite "
  "l'échantillonnage, l'ETL et l'ingestion. Les données restent hors de Git.")

H("7. Limites", 2)
bullets(["Le traitement est local et par lots : il n'y a ni cluster ni flux en temps réel.",
         "Le jeu public (2019) et la boutique couvrent des périodes différentes : les indicateurs datés, "
         "comme la récence, se calculent sur une seule source à la fois.",
         "Les produits fictifs de la boutique n'existent pas dans le jeu public : les recommandations issues "
         "de ce jeu ne leur correspondent pas sans catalogue commun.",
         "L'API actuelle ne sert qu'à collecter les événements et n'a pas d'authentification."])

out = HERE / "chapitre_pipeline_architecture.docx"
doc.save(out)
print("Chapitre :", out)
