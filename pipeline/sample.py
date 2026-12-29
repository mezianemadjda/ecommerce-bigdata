"""T09 - Échantillonne le fichier brut pour des ordinateurs de 8 Go.

On tire des UTILISATEURS (pas des lignes) : chaque utilisateur gardé conserve tout
son historique, ce qui est nécessaire pour le RFM, l'entonnoir et les recommandations.
Le tirage est déterministe : deux membres obtiennent le même échantillon.

Usage : python pipeline/sample.py data/raw/2019-Oct.csv [--percent 5]
"""
import argparse

from pyspark.sql import functions as F

from spark_common import DATA, get_spark, save_stats

parser = argparse.ArgumentParser()
parser.add_argument("input")
parser.add_argument("--percent", type=int, default=5, choices=range(1, 101), metavar="1..100")
args = parser.parse_args()

spark = get_spark("sample")
raw = spark.read.csv(args.input, header=True)
kept = raw.where(F.pmod(F.crc32(F.col("user_id")), F.lit(100)) < args.percent)
output = str(DATA / "sample")
kept.write.mode("overwrite").parquet(output)

sample = spark.read.parquet(output)
save_stats("sample", {
    "fichier": args.input.replace("\\", "/").split("/")[-1],
    "pourcentage_utilisateurs": args.percent,
    "lignes_fichier": raw.count(),
    "lignes_echantillon": sample.count(),
    "utilisateurs_echantillon": sample.select("user_id").distinct().count(),
})
