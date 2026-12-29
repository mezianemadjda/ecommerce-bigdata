"""Session Spark et règles communes à l'ETL et à l'ingestion."""
import json
import os
from pathlib import Path

from pyspark.sql import SparkSession, functions as F

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.getenv("DATA_DIR", ROOT / "data"))
LAKE = DATA / "lake" / "events"

# Ordre des colonnes du lac (voir docs/schemas/EVENTS.md)
COLUMNS = ["event_time", "event_type", "product_id", "category_code", "brand",
           "price", "quantity", "user_id", "user_session", "order_id"]


def get_spark(name):
    spark = (SparkSession.builder.appName(name).master("local[*]")
             .config("spark.driver.memory", os.getenv("SPARK_MEMORY", "3g"))
             .config("spark.sql.shuffle.partitions", "16")
             .config("spark.sql.session.timeZone", "UTC")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def reject_reason():
    """Première règle non respectée, ou null si la ligne est valide."""
    return (F.when(F.col("event_time").isNull(), "date_invalide")
            .when(F.col("event_type").isNull() | ~F.col("event_type").isin("view", "cart", "purchase"),
                  "type_non_gere")
            .when(F.col("product_id").isNull(), "produit_manquant")
            .when(F.col("price").isNull() | ~(F.col("price") > 0), "prix_invalide")
            .when(F.col("quantity").isNull() | (F.col("quantity") < 1), "quantite_invalide"))


def write_partition(df, source):
    """Remplace entièrement la partie `source` du lac : relancer ne crée pas de doublons."""
    path = str(LAKE / f"source={source}")
    (df.withColumn("event_date", F.to_date("event_time"))
       .repartition("event_date")
       .write.mode("overwrite").partitionBy("event_date").parquet(path))


def save_stats(name, stats):
    folder = DATA / "stats"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(stats, indent=2, ensure_ascii=False))
