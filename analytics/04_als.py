"""T18 - Recommandations ALS (retour implicite) et évaluation."""
from pyspark.ml.recommendation import ALS
from pyspark.sql import functions as F, Window
from common import get_spark, load_events, clean, save, record

K = 10                       # nombre de produits recommandés
MIN_INTERACTIONS = 3         # produits distincts minimum par utilisateur
WEIGHTS = {"view": 1.0, "cart": 3.0, "purchase": 5.0}
GRID = [(rank, alpha) for rank in (10, 30) for alpha in (1.0, 10.0)]

spark = get_spark("als")
df = clean(load_events(spark)).where("user_id is not null")
w = F.create_map(*[F.lit(v) for kv in WEIGHTS.items() for v in kv])
df = df.withColumn("w", w[F.col("event_type")]).withColumn("ts", F.col("event_time").cast("long")).cache()

# ALS exige des identifiants entiers : on crée deux tables de correspondance
def index(col, name):
    return spark.createDataFrame(
        df.select(col).distinct().rdd.map(lambda r: r[0]).zipWithIndex(), f"{col} string, {name} int").cache()


users, items = index("user_id", "u"), index("product_id", "i")
data = df.join(users, "user_id").join(items, "product_id").select("u", "i", "w", "ts").cache()


def ratings(d):
    r = d.groupBy("u", "i").agg(F.log1p(F.sum("w")).alias("r"))
    keep = r.groupBy("u").count().where(F.col("count") >= MIN_INTERACTIONS).select("u")
    return r.join(keep, "u").cache()


def train(r, rank, alpha):
    return ALS(userCol="u", itemCol="i", ratingCol="r", implicitPrefs=True, rank=rank, alpha=alpha,
               regParam=0.1, maxIter=10, nonnegative=True, seed=42, coldStartStrategy="drop").fit(r)


def top_k(scored, seen):
    """Retire les produits déjà vus puis garde les K meilleurs par utilisateur."""
    win = Window.partitionBy("u").orderBy(F.desc("score"), "i")
    return (scored.join(seen.select("u", "i"), ["u", "i"], "left_anti")
            .withColumn("rank", F.row_number().over(win)).where(F.col("rank") <= K))


def als_recs(model, seen, who):
    raw = model.recommendForUserSubset(who, K * 10)
    scored = raw.select("u", F.explode("recommendations").alias("x")).select(
        "u", F.col("x.i").alias("i"), F.col("x.rating").alias("score"))
    return top_k(scored, seen)


def popular_recs(seen, who):
    """Référence à battre : les produits les plus populaires."""
    pop = seen.groupBy("i").agg(F.sum("r").alias("score")).orderBy(F.desc("score"), "i").limit(K * 10)
    return top_k(who.crossJoin(F.broadcast(pop)), seen)


def metrics(recs, truth, who):
    hits = recs.join(truth, ["u", "i"]).groupBy("u").count()
    n = truth.groupBy("u").agg(F.count("*").alias("n"))
    m = (who.join(n, "u").join(hits, "u", "left").fillna(0, ["count"])
         .agg(F.avg(F.col("count") / K).alias("precision"),
              F.avg(F.col("count") / F.col("n")).alias("recall"),
              F.avg((F.col("count") > 0).cast("int")).alias("hit_rate"),
              F.count("*").alias("users")).first().asDict())
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}


def split(start, end):
    """Entraînement avant `start` ; vérité = nouveaux produits vus entre `start` et `end`."""
    seen = ratings(data.where(F.col("ts") < start))
    truth = (data.where((F.col("ts") >= start) & (F.col("ts") < end)).select("u", "i").distinct()
             .join(seen.select("u", "i"), ["u", "i"], "left_anti").cache())
    who = truth.select("u").distinct().join(seen.select("u").distinct(), "u").cache()
    if who.count() == 0:
        raise SystemExit("Pas assez d'historique pour évaluer le modèle.")
    return seen, truth, who


# Découpage temporel : 70 % entraînement, 15 % validation, 15 % test
t1, t2 = data.approxQuantile("ts", [0.70, 0.85], 0.001)
t_end = data.agg(F.max("ts")).first()[0] + 1

seen, truth, who = split(t1, t2)
validation = []
for rank, alpha in GRID:
    m = metrics(als_recs(train(seen, rank, alpha), seen, who), truth, who)
    validation.append(dict(rank=rank, alpha=alpha, **m))
    print(validation[-1])
best = max(validation, key=lambda m: m["recall"])

seen, truth, who = split(t2, t_end)
als_test = metrics(als_recs(train(seen, best["rank"], best["alpha"]), seen, who), truth, who)
pop_test = metrics(popular_recs(seen, who), truth, who)
print("Test ALS        :", als_test)
print("Test popularité :", pop_test)

# Modèle final sur toutes les données
full = ratings(data)
model = train(full, best["rank"], best["alpha"])
final = als_recs(model, full, full.select("u").distinct())
save(final.join(users, "u").join(items, "i")
     .select("user_id", "product_id", "rank", F.round("score", 4).alias("score"))
     .orderBy("user_id", "rank"), "recommendations")
# Repli pour les visiteurs sans historique
save(full.groupBy("i").agg(F.round(F.sum("r"), 2).alias("score")).join(items, "i")
     .orderBy(F.desc("score"), "product_id").limit(K).select("product_id", "score"), "popular_products")

record("als", dict(k=K, weights=WEIGHTS, min_interactions=MIN_INTERACTIONS, validation=validation,
                   best=dict(rank=best["rank"], alpha=best["alpha"]), test=als_test, baseline=pop_test))
