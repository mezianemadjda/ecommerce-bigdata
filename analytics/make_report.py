"""T26 - Génère le chapitre « Analyses et machine learning » à partir des résultats.

Usage : python make_report.py          (après 01 à 04)
        python make_report.py --test   (ajoute la mention « données de test »)
"""
import json, sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from common import OUT

r = json.loads((OUT / "results.json").read_text())
e, k, s, a = r["eda"], r["kpi"], r["rfm"], r["als"]
# Chiffres du pipeline (échantillonnage et nettoyage), s'ils sont disponibles
STATS = OUT.parent.parent / "data" / "stats"
etl, sample = (json.loads((STATS / f).read_text()) if (STATS / f).exists() else None
               for f in ("etl.json", "sample.json"))
TEST = "--test" in sys.argv


def n(x, d=0):
    """Format français : 12 345,67"""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


doc = Document()
style = doc.styles["Normal"]
style.font.name, style.font.size = "Calibri", Pt(11)
H, P = doc.add_heading, doc.add_paragraph


def table(head, rows):
    t = doc.add_table(rows=1, cols=len(head), style="Light Grid Accent 1")
    for i, h in enumerate(head):
        t.rows[0].cells[i].text = h
    for row in rows:
        for i, v in enumerate(t.add_row().cells):
            v.text = str(row[i])
    P()


def figure(name, caption):
    doc.add_picture(str(OUT / name), width=Inches(5.8))
    P(caption, style="Caption")


H("Analyses et machine learning", 1)
if TEST:
    run = P().add_run("BROUILLON : chiffres issus de données de test générées. À régénérer sur les vraies données.")
    run.bold, run.font.color.rgb = True, RGBColor(0xC0, 0, 0)

H("1. Analyse exploratoire", 2)
intro = ""
if sample and not TEST:
    intro = (f"Les données proviennent du jeu public Kaggle. Un échantillon de {sample['pourcentage_utilisateurs']} % "
             "des utilisateurs a été tiré. ")
if etl and not TEST:
    cleaning = (f"Le pipeline a lu {n(etl['lignes_lues'])} événements, rejeté {n(sum(etl['rejets'].values()))} "
                f"lignes invalides et retiré {n(etl['doublons_retires'])} doublons : "
                f"{n(e['rows_clean'])} événements sont analysés. ")
else:
    cleaning = f"Sur {n(e['rows_raw'])} événements lus, {n(e['rows_clean'])} sont conservés après nettoyage. "
P(f"{intro}La période couverte va du {str(e['start'])[:10]} au {str(e['end'])[:10]}. {cleaning}"
  f"Ces événements concernent {n(e['users'])} utilisateurs, {n(e['products'])} produits "
  f"et {n(e['sessions'])} sessions. La moitié des utilisateurs génèrent au plus "
  f"{n(e['events_per_user_quantiles'][0])} événements ; le prix médian d'un produit est de {n(e['price_quantiles'][1], 2)}.")
table(["Colonne", "Valeurs manquantes (%)"], [(c, n(v, 2)) for c, v in e["nulls_pct"].items()])
figure("fig_types.png", "Figure 1 : répartition des événements par type")
figure("fig_daily.png", "Figure 2 : activité quotidienne")
figure("fig_categories.png", "Figure 3 : catégories les plus actives")

H("2. Indicateurs clés et entonnoir de conversion", 2)
P("Une commande correspond à un identifiant de commande ou, à défaut, à une session contenant un achat. La devise des montants reste à confirmer.")
table(["Indicateur", "Valeur"], [
    ("Chiffre d'affaires", n(k["revenue"], 2)), ("Commandes", n(k["orders"])), ("Acheteurs", n(k["buyers"])),
    ("Panier moyen", n(k["avg_order_value"], 2)), ("Conversion par session", n(k["session_conversion_pct"], 2) + " %"),
    ("Vue vers panier", n(k["view_to_cart_pct"], 2) + " %"),
    ("Panier vers achat", n(k["cart_to_purchase_pct"], 2) + " %"),
    ("Clients récurrents", n(k["repeat_buyer_pct"], 2) + " %")])
f = k["funnel"]
P(f"Entonnoir : {n(f['view'])} sessions avec consultation, {n(f['cart'])} avec ajout au panier, "
  f"{n(f['purchase'])} avec ajout au panier puis achat. La perte la plus forte se situe "
  + ("entre la consultation et le panier." if k["view_to_cart_pct"] < k["cart_to_purchase_pct"]
     else "entre le panier et l'achat."))

H("3. Segmentation des clients (RFM et K-Means)", 2)
P("Chaque acheteur est décrit par sa récence (jours depuis le dernier achat), sa fréquence (nombre de commandes) "
  "et le montant dépensé. Les trois variables sont transformées par log(1 + x) puis standardisées. "
  f"Le nombre de segments est choisi entre 3 et 6 par le score de silhouette : k = {s['k']} "
  f"(silhouette = {n(s['silhouette'][str(s['k'])], 3)}), sur {n(s['buyers'])} acheteurs.")
table(["Segment", "Profil", "Clients", "Récence", "Fréquence", "Montant"],
      [(g["segment"], g["description"], n(g["customers"]), n(g["recency"], 1), n(g["frequency"], 2),
        n(g["monetary"], 2)) for g in s["segments"]])
P("Les segments sont classés du plus au moins intéressant commercialement. Le premier est à fidéliser en "
  "priorité ; les derniers relèvent plutôt d'actions de relance.")

H("4. Système de recommandation (ALS)", 2)
P("Les interactions sont traitées comme un retour implicite : vue = 1, panier = 3, achat = 5, sommées par couple "
  f"utilisateur-produit puis transformées par log(1 + x). Seuls les utilisateurs ayant au moins "
  f"{a['min_interactions']} produits distincts sont modélisés. Le découpage est temporel (70 % entraînement, "
  f"15 % validation, 15 % test). Les produits déjà vus sont exclus. Le meilleur réglage sur la validation "
  f"est rank = {a['best']['rank']} et alpha = {n(a['best']['alpha'], 0)} (regParam = 0,1, 10 itérations).")
t, b = a["test"], a["baseline"]
table([f"Métrique sur le test (K = {a['k']})", "ALS", "Popularité (référence)"],
      [(lab, n(t[m], 4), n(b[m], 4)) for lab, m in
       (("Precision@K", "precision"), ("Recall@K", "recall"), ("Taux de succès", "hit_rate"))])
if t["recall"] > b["recall"]:
    P(f"Sur {n(t['users'])} utilisateurs de test, ALS obtient un rappel supérieur à celui des produits les plus "
      f"populaires ({n(100 * t['recall'], 1)} % contre {n(100 * b['recall'], 1)} %).")
else:
    P(f"Sur {n(t['users'])} utilisateurs de test, ALS ne dépasse pas la recommandation des produits les plus "
      "populaires en rappel. Les données par utilisateur sont probablement trop rares pour ce réglage.")

H("5. Limites", 2)
for x in ("L'évaluation est hors ligne : elle ne mesure pas l'effet réel des recommandations sur les ventes.",
          "Les visiteurs anonymes et les nouveaux utilisateurs reçoivent les produits populaires.",
          "La recherche des hyperparamètres est volontairement réduite pour s'exécuter sur une machine modeste.",
          "Une courte période d'observation limite le sens de la récence et de la fréquence."):
    P(x, style="List Bullet")

doc.save(OUT / "chapitre_analyses_ML.docx")
print("Chapitre :", OUT / "chapitre_analyses_ML.docx")
