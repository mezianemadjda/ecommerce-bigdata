"""T13 - ETL Spark : données brutes (CSV ou Parquet) vers Parquet nettoyé.

Usage : python pipeline/etl.py data/sample
Sortie : data/lake/events/source=public/event_date=AAAA-MM-JJ/
"""
import sys

from pyspark.sql import functions as F

from spark_common import COLUMNS, get_spark, reject_reason, save_stats, write_partition

if len(sys.argv) != 2:
    sys.exit("Usage : python pipeline/etl.py <fichier.csv | dossier_parquet>")
source = sys.argv[1]

spark = get_spark("etl")
raw = (spark.read.csv(source, header=True) if source.endswith((".csv", ".csv.gz"))
       else spark.read.parquet(source))


def text(name):
    """Colonne texte nettoyée ; une chaîne vide devient null."""
    value = F.trim(F.col(name).cast("string"))
    return F.when(value != "", value)


typed = raw.select(
    F.try_to_timestamp(F.regexp_replace(F.col("event_time").cast("string"), " UTC$", "")).alias("event_time"),
    F.lower(text("event_type")).alias("event_type"),
    text("product_id").alias("product_id"),
    text("category_code").alias("category_code"),
    text("brand").alias("brand"),
    F.col("price").try_cast("double").alias("price"),
    F.lit(1).alias("quantity"),
    text("user_id").alias("user_id"),
    text("user_session").alias("user_session"),
    F.lit(None).cast("string").alias("order_id"),
).withColumn("reason", reject_reason()).cache()

rejected = {r["reason"]: r["count"] for r in typed.where("reason is not null").groupBy("reason").count().collect()}
valid = typed.where("reason is null").select(COLUMNS)
valid_count = valid.count()
if valid_count == 0:
    sys.exit(f"Aucune ligne valide, rien n'est écrit. Rejets : {rejected}")

clean = valid.dropDuplicates().cache()
clean_count = clean.count()
write_partition(clean, "public")

save_stats("etl", {
    "lignes_lues": typed.count(),
    "rejets": rejected,
    "doublons_retires": valid_count - clean_count,
    "lignes_ecrites": clean_count,
    "jours": clean.select(F.to_date("event_time")).distinct().count(),
})
