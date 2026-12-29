"""T09 - Télécharge un mois du jeu public (environ 5 Go décompressé) dans data/raw/.

Usage : python pipeline/download.py [2019-Oct.csv]
Si le téléchargement automatique échoue : se connecter sur kaggle.com, télécharger
le fichier à la main et le placer dans data/raw/.
"""
import shutil
import sys

from spark_common import DATA

DATASET = "mkechinov/ecommerce-behavior-data-from-multi-category-store"

name = sys.argv[1] if len(sys.argv) > 1 else "2019-Oct.csv"
target = DATA / "raw" / name
if target.exists():
    sys.exit(f"Déjà présent : {target}")

try:
    import kagglehub
    downloaded = kagglehub.dataset_download(DATASET, path=name)
except Exception as error:
    sys.exit(f"Échec : {error}\nTéléchargement manuel : https://www.kaggle.com/datasets/{DATASET}\n"
             f"puis copier {name} dans {target.parent}")

target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(downloaded, target)
print("Fichier prêt :", target)
