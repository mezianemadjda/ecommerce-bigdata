"""Code commun : session Spark, lecture des événements, écriture des résultats."""
import json, os, sys
from pathlib import Path
from pyspark.sql import SparkSession, functions as F

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# PostgreSQL (facultatif) : si PG_URL est vide, on écrit seulement les CSV.
PG_URL = os.getenv("PG_URL", "")            # ex. jdbc:postgresql://localhost:5432/ecommerce
PG_USER = os.getenv("PG_USER", "postgres")
PG_PASSWORD = os.getenv("PG_PASSWORD", "postgres")


def get_spark(name):
    b = (SparkSession.builder.appName(name).master("local[*]")
         .config("spark.driver.memory", os.getenv("SPARK_MEMORY", "3g"))
         .config("spark.sql.shuffle.partitions", "16")
         .config("spark.sql.session.timeZone", "UTC")
         .config("spark.sql.execution.arrow.pyspark.enabled", "false"))
    if PG_URL:
        jar = os.getenv("PG_JAR")           # jar local, sinon téléchargé par Spark
        b = (b.config("spark.jars", jar).config("spark.driver.extraClassPath", jar) if jar
             else b.config("spark.jars.packages", "org.postgresql:postgresql:42.7.4"))
    spark = b.getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def load_events(spark):
    """Lit le jeu de données public (CSV/Parquet) ou les événements de la boutique (JSONL).

    Usage : python <script>.py chemin1 [chemin2 ...]
    """
    paths = sys.argv[1:]
    if not paths:
        sys.exit("Usage : python script.py <events.csv | dossier_parquet | events.jsonl> ...")
    frames = []
    for p in paths:
        if p.endswith((".csv", ".csv.gz")):
            df = spark.read.csv(p, header=True)
        elif p.endswith((".jsonl", ".json")):
            df = spark.read.json(p)
        else:
            df = spark.read.parquet(p)

        def col(*names):
            for n in names:
                if n in df.columns:
                    return F.col(n)
            return F.lit(None)

        frames.append(df.select(
            F.to_timestamp(F.regexp_replace(col("event_time", "timestamp").cast("string"), " UTC$", "")).alias("event_time"),
            F.when(col("event_type") == "add_to_cart", "cart").otherwise(col("event_type")).alias("event_type"),
            col("product_id").cast("string").alias("product_id"),
            col("category_code").cast("string").alias("category"),
            col("price").cast("double").alias("price"),
            F.coalesce(col("quantity").cast("int"), F.lit(1)).alias("quantity"),
            col("user_id").cast("string").alias("user_id"),
            col("user_session", "session_id").cast("string").alias("session_id"),
            col("order_id").cast("string").alias("order_id"),
        ))
    events = frames[0]
    for f in frames[1:]:
        events = events.unionByName(f)
    return events


def clean(events):
    """Retire les lignes inutilisables. Les visiteurs anonymes (user_id nul) sont gardés."""
    return (events
            .where(F.col("event_time").isNotNull() & F.col("product_id").isNotNull())
            .where(F.col("event_type").isin("view", "cart", "purchase"))
            .where(F.col("price") > 0)
            .dropDuplicates())


def save(df, table):
    """Écrit un résultat (petit) en CSV et, si configuré, dans PostgreSQL."""
    df.toPandas().to_csv(OUT / f"{table}.csv", index=False)
    if PG_URL:
        (df.write.format("jdbc").mode("overwrite").option("truncate", "true")
         .option("url", PG_URL).option("dbtable", table)
         .option("user", PG_USER).option("password", PG_PASSWORD)
         .option("driver", "org.postgresql.Driver").save())


def record(section, values):
    """Ajoute des chiffres dans outputs/results.json (lu par make_report.py)."""
    f = OUT / "results.json"
    data = json.loads(f.read_text()) if f.exists() else {}
    data[section] = values
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str))
