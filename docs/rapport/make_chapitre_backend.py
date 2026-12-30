"""T24 - Génère docs/rapport/chapitre_backend_tests.docx et ses diagrammes UML.

Usage : python docs/rapport/make_chapitre_backend.py   (nécessite Graphviz, matplotlib, python-docx)
"""
import subprocess
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Cm, Pt

HERE = Path(__file__).parent
TMP = Path(tempfile.mkdtemp())


def dot(name, source):
    target = TMP / f"{name}.png"
    subprocess.run(["dot", "-Tpng", "-Gdpi=160", "-o", str(target)], input=source.encode(), check=True)
    return target


def use_cases():
    cases = {"c": "Consulter le catalogue", "a": "S'inscrire / se connecter", "o": "Passer une commande",
             "r": "Recevoir des recommandations", "e": "Enregistrer les événements",
             "s": "Calculer les recommandations"}
    nodes = "".join(f'{k} [label="{v}", shape=ellipse];' for k, v in cases.items())
    return dot("cas", f'''digraph {{ rankdir=LR; node [fontname="Arial", fontsize=11]; edge [arrowhead=none];
      V [label="Visiteur", shape=box]; C [label="Client connecté", shape=box]; S [label="Spark", shape=box];
      subgraph cluster_s {{ label="Boutique et API"; fontname="Arial"; {nodes} }}
      V->c; V->a; V->r; V->e [label="si consentement", fontsize=9, fontname="Arial"]; C->o; C->r;
      s->S; C->V [arrowhead=empty, label="hérite", fontsize=9, fontname="Arial", constraint=false]; }}''')


def classes():
    def box(name, fields):
        rows = "".join(f'<TR><TD ALIGN="LEFT">{f}</TD></TR>' for f in fields)
        return (f'{name} [label=<<TABLE BORDER="1" CELLBORDER="0"><TR><TD BGCOLOR="#dbe5f1"><B>{name}</B></TD></TR>'
                f'<HR/>{rows}</TABLE>>];')

    body = "".join([
        box("User", ["id : text PK", "name : text", "email : text unique", "password_hash : text",
                     "created_at : timestamptz"]),
        box("Order", ["id : text PK", "user_id : text FK", "total : numeric", "status : text",
                      "full_name, address,", "city, postal_code : text", "created_at : timestamptz"]),
        box("OrderItem", ["order_id : text PK FK", "product_id : text PK FK", "quantity : int",
                          "unit_price : numeric"]),
        box("Product", ["id : text PK", "name : text", "category : text FK", "price : numeric",
                        "rating : numeric", "stock : int", "emoji, description : text"]),
        box("Category", ["id : text PK", "name : text"]),
    ])
    return dot("classes", f'''digraph {{ rankdir=TB; nodesep=0.8; node [shape=plaintext, fontname="Arial", fontsize=10];
      edge [arrowhead=none, fontname="Arial", fontsize=10]; {body}
      {{rank=same; User; Order; OrderItem}} {{rank=same; Category; Product}}
      User->Order [taillabel="1", headlabel="0..*"]; Order->OrderItem [taillabel="1", headlabel="1..*"];
      OrderItem->Product [dir=none, taillabel="0..*", headlabel="1"];
      Category->Product [taillabel="1", headlabel="0..*"]; }}''')


def sequence():
    actors = ["Client", "Boutique React", "API FastAPI", "PostgreSQL", "Journal / Spark"]
    steps = [(0, 1, "payer le panier"), (1, 2, "POST /orders (jeton)"), (2, 3, "diminuer le stock, insérer"),
             (3, 2, "commande validée"), (2, 1, "201 commande"), (1, 2, "POST /events (achat)"),
             (2, 4, "une ligne JSON"), (4, 3, "recommandations (Spark)"),
             (1, 2, "GET /recommendations"), (2, 3, "lire les recommandations"), (2, 1, "liste de produits")]
    fig, ax = plt.subplots(figsize=(10, 6.5))
    for i, a in enumerate(actors):
        ax.plot([i, i], [0, -len(steps) - .5], "--", color="#999", lw=1)
        ax.text(i, .4, a, ha="center", bbox=dict(boxstyle="square", fc="white"))
    for n, (a, b, label) in enumerate(steps, 1):
        ax.annotate("", xy=(b, -n), xytext=(a, -n), arrowprops=dict(arrowstyle="->"))
        ax.text((a + b) / 2, -n + .12, label, ha="center", fontsize=9)
    ax.set_xlim(-.5, 4.5)
    ax.set_ylim(-len(steps) - .6, 1)
    ax.axis("off")
    target = TMP / "sequence.png"
    fig.savefig(target, dpi=160, bbox_inches="tight")
    return target


doc = Document()
doc.styles["Normal"].font.size = Pt(11)
H, P = doc.add_heading, doc.add_paragraph


def bullets(items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def table(rows):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            t.rows[i].cells[j].text = value


def figure(path, caption, width=16):
    doc.add_picture(str(path), width=Cm(width))
    P(caption, style="Caption")


H("Backend, base de données et tests", 0)
H("1. Rôle du backend", 1)
P("Le backend relie la boutique aux données. Il sert le catalogue, gère les comptes et les commandes, "
  "journalise l'activité des visiteurs et renvoie dans la boutique les recommandations calculées par Spark : "
  "collecter, traiter, analyser, agir.")
table([["Élément", "Choix", "Raison"],
       ["API", "FastAPI (Python)", "Validation automatique et contrat OpenAPI"],
       ["Base", "PostgreSQL 16", "Transactions ; destination des analyses Spark"],
       ["Journal", "JSON Lines", "Une ligne par événement, lisible par Spark"],
       ["Connexion", "Jeton JWT, mot de passe haché avec scrypt", "Aucun mot de passe en clair"],
       ["Déploiement", "Docker Compose", "Même environnement pour l'équipe"]])

H("2. Cas d'utilisation", 1)
figure(use_cases(), "Figure 1. Diagramme des cas d'utilisation")

H("3. API REST", 1)
P("Le contrat complet est dans docs/api/openapi.json. La boutique appelle l'API par un seul module, "
  "src/api, ce qui permet de passer des données fictives à l'API réelle sans modifier les pages.")
table([["Méthode", "Route", "Rôle"],
       ["GET", "/categories", "Liste des catégories"],
       ["GET", "/products", "Produits, filtre et recherche"],
       ["GET", "/products/{id}", "Détail d'un produit"],
       ["POST", "/auth/register, /auth/login", "Inscription et connexion"],
       ["POST", "/orders", "Enregistrer une commande"],
       ["GET", "/recommendations", "Produits recommandés"],
       ["POST", "/events", "Événement de suivi"],
       ["GET", "/health", "État du service"]])

H("4. Base de données", 1)
figure(classes(), "Figure 2. Diagramme de classes de la base relationnelle")
P("Les tables analytiques (kpi_global, kpi_funnel, kpi_daily, kpi_top_products, customer_segments, "
  "segment_profiles, recommendations, popular_products) sont remplies par Spark. Elles n'ont pas de clé "
  "étrangère, car le jeu de données public contient des produits absents de la boutique. Le schéma est "
  "décrit dans un script SQL relançable ; il n'y a pas d'outil de migrations versionnées.")

H("5. Fonctionnement et sécurité", 1)
figure(sequence(), "Figure 3. Séquence d'un achat jusqu'à la recommandation")
bullets([
    "La commande est enregistrée dans une seule transaction : si un article manque, rien n'est modifié.",
    "Le stock est vérifié et diminué dans la même instruction, pour éviter la survente.",
    "Le prix est relu en base ; l'utilisateur est celui du jeton.",
    "Les requêtes SQL sont paramétrées, ce qui protège contre l'injection SQL.",
    "Les événements ne sont envoyés par la boutique qu'après consentement ; leur format est vérifié.",
    "Les recommandations personnelles ne sont données qu'à leur propriétaire."])

H("6. Tests et résultats", 1)
P("Tests automatiques de l'API (pytest) sur une base PostgreSQL réelle : 24 tests réussis sur 24, "
  "exécutés le 30 décembre 2026.")
table([["Domaine", "Vérifications"],
       ["Catalogue", "Liste, filtre, recherche, détail, produit inconnu"],
       ["Comptes", "Inscription, doublon, connexion refusée, mot de passe haché, message d'erreur lisible"],
       ["Commandes", "Prix du serveur, connexion obligatoire, tout ou rien, stock, commandes simultanées"],
       ["Recommandations", "Produits proches, personnelles, repli sans analyse"],
       ["Événements", "Une ligne par événement, envois simultanés, événements invalides refusés"]])
P("Scénario de bout en bout (tests/e2e/run_demo.py) : inscription, consultation et ajout de 3 produits, "
  "paiement, journal des événements, ingestion Spark, KPI, segmentation, ALS, puis affichage des "
  "recommandations sur l'accueil. Il a réussi 3 fois de suite, en environ 130 secondes par passage, avec "
  "3 vues, 3 ajouts au panier et 3 achats enregistrés à chaque fois.")

H("7. Limites", 1)
bullets([
    "Le scénario ajoute un historique simulé (visiteurs « sim- ») : il prouve que la chaîne fonctionne, "
    "pas que les recommandations sont pertinentes.",
    "Les tests ont été exécutés avec les services lancés directement sous Linux ; Docker Compose reste à vérifier.",
    "Le recalcul des recommandations est lancé à la main, il n'est pas en temps réel.",
    "Le paiement est fictif. HTTPS, la limitation des tentatives de connexion et la révocation des jetons "
    "ne sont pas traités."])

out = HERE / "chapitre_backend_tests.docx"
doc.save(out)
print("Chapitre écrit :", out)
