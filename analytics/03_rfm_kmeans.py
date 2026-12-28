"""T17 - Segmentation des clients : RFM + K-Means."""
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import ClusteringEvaluator
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.sql import functions as F
from common import get_spark, load_events, clean, save, record

spark = get_spark("rfm")
buys = (clean(load_events(spark)).where("event_type = 'purchase' and user_id is not null")
        .withColumn("order_key", F.coalesce("order_id", "session_id")))
ref = buys.agg(F.max("event_time")).first()[0]

rfm = buys.groupBy("user_id").agg(
    F.datediff(F.lit(ref), F.max("event_time")).alias("recency"),
    F.countDistinct("order_key").alias("frequency"),
    F.round(F.sum(F.col("price") * F.col("quantity")), 2).alias("monetary"))

# log1p réduit l'effet des très gros clients, puis standardisation
x = rfm
for c in ("recency", "frequency", "monetary"):
    x = x.withColumn(f"log_{c}", F.log1p(c))
x = VectorAssembler(inputCols=["log_recency", "log_frequency", "log_monetary"], outputCol="v").transform(x)
x = StandardScaler(inputCol="v", outputCol="features", withMean=True).fit(x).transform(x).cache()
n = x.count()
if n < 10:
    raise SystemExit(f"Seulement {n} acheteurs : pas assez pour segmenter.")

# Choix de k par le score de silhouette
scores, models = {}, {}
evaluator = ClusteringEvaluator()
for k in range(3, 7):
    m = KMeans(k=k, seed=42, maxIter=40).fit(x)
    scores[k] = round(evaluator.evaluate(m.transform(x)), 4)
    models[k] = m
    print(f"k={k} silhouette={scores[k]}")
best = max(scores, key=scores.get)
pred = models[best].transform(x).cache()

# Classement des segments : récence faible, fréquence et montant élevés = meilleur
prof = pred.groupBy("prediction").agg(
    F.count("*").alias("customers"), F.avg("recency").alias("recency"),
    F.avg("frequency").alias("frequency"), F.avg("monetary").alias("monetary"),
).toPandas()
z = lambda s: (s - s.mean()) / (s.std() or 1)
prof["score"] = z(prof.frequency) + z(prof.monetary) - z(prof.recency)
prof = prof.sort_values("score", ascending=False).reset_index(drop=True)
prof["segment"] = [f"Segment {i + 1}" for i in range(len(prof))]


def describe(r):
    """Description calculée par rapport à la moyenne de tous les clients."""
    return ", ".join([
        "achat récent" if r.recency <= overall["recency"] else "inactif depuis longtemps",
        "fréquent" if r.frequency > overall["frequency"] else "peu fréquent",
        "forte dépense" if r.monetary > overall["monetary"] else "faible dépense"])


overall = rfm.agg(F.avg("recency").alias("recency"), F.avg("frequency").alias("frequency"),
                  F.avg("monetary").alias("monetary")).first().asDict()
prof["description"] = prof.apply(describe, axis=1)
prof = prof.round({"recency": 1, "frequency": 2, "monetary": 2})
names = spark.createDataFrame(prof[["prediction", "segment", "description"]])

save(pred.join(names, "prediction").select("user_id", "recency", "frequency", "monetary", "segment", "description"),
     "customer_segments")
table = prof[["segment", "description", "customers", "recency", "frequency", "monetary"]]
save(spark.createDataFrame(table), "segment_profiles")
record("rfm", dict(buyers=n, k=best, silhouette=scores, segments=table.to_dict("records")))
print(table.to_string(index=False))
