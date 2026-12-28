"""T16 - KPI et entonnoir de conversion -> PostgreSQL."""
from pyspark.sql import functions as F
from common import get_spark, load_events, clean, save, record

spark = get_spark("kpi")
df = clean(load_events(spark)).cache()

buys = (df.where("event_type = 'purchase'")
        .withColumn("amount", F.col("price") * F.col("quantity"))
        # sans order_id (jeu public), une commande = une session d'achat
        .withColumn("order_key", F.coalesce("order_id", "session_id"))
        .cache())

g = buys.agg(F.round(F.sum("amount"), 2).alias("revenue"), F.countDistinct("order_key").alias("orders"),
             F.countDistinct("user_id").alias("buyers"), F.sum("quantity").alias("items")).first()
if not g["orders"]:
    raise SystemExit("Aucun achat dans les données : KPI impossibles.")

# Entonnoir par session (chaque étape inclut la précédente)
flags = df.where("session_id is not null").groupBy("session_id").agg(
    *[F.max((F.col("event_type") == t).cast("int")).alias(t) for t in ("view", "cart", "purchase")])
f = flags.agg(F.sum("view").alias("v"),
              F.sum(F.col("view") * F.col("cart")).alias("c"),
              F.sum(F.col("view") * F.col("cart") * F.col("purchase")).alias("p"),
              F.sum(F.col("view") * F.col("purchase")).alias("vp")).first()


def pct(a, b):
    return round(100 * a / b, 2) if b else 0.0


funnel = [(1, "view", f["v"], 100.0), (2, "cart", f["c"], pct(f["c"], f["v"])),
          (3, "purchase", f["p"], pct(f["p"], f["v"]))]
save(spark.createDataFrame(funnel, "step int, stage string, sessions long, pct_of_views double"), "kpi_funnel")

repeat = buys.groupBy("user_id").agg(F.countDistinct("order_key").alias("n")).where("n > 1").count()
kpis = dict(revenue=g["revenue"], orders=g["orders"], buyers=g["buyers"], items=g["items"],
            avg_order_value=round(g["revenue"] / g["orders"], 2),
            session_conversion_pct=pct(f["vp"], f["v"]),
            view_to_cart_pct=pct(f["c"], f["v"]), cart_to_purchase_pct=pct(f["p"], f["c"]),
            repeat_buyer_pct=pct(repeat, g["buyers"]))
save(spark.createDataFrame([(k, float(v)) for k, v in kpis.items()], "kpi string, value double"), "kpi_global")

save(buys.groupBy(F.to_date("event_time").alias("day"))
     .agg(F.round(F.sum("amount"), 2).alias("revenue"), F.countDistinct("order_key").alias("orders"))
     .orderBy("day"), "kpi_daily")
top = (buys.groupBy("product_id").agg(F.sum("quantity").alias("units"), F.round(F.sum("amount"), 2).alias("revenue"))
       .orderBy(F.desc("revenue"), "product_id").limit(20))
save(top, "kpi_top_products")

record("kpi", dict(**kpis, funnel={s: n for _, s, n, _ in funnel},
                   top_products=[r.asDict() for r in top.limit(5).collect()]))
print("KPI terminés :", kpis)
