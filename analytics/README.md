# Analytics and ML (Hiba)

Needs Python 3.10+ and Java 17 or 21. On Windows, run it in WSL or the team's Docker container.

## Run

```bash
cd analytics
pip install -r requirements.txt

# optional: write the tables to PostgreSQL too
export PG_URL=jdbc:postgresql://localhost:5432/ecommerce
export PG_USER=postgres PG_PASSWORD=postgres

DATA=/path/to/sampled_events.csv      # CSV or Parquet folder
python 01_eda.py $DATA
python 02_kpi.py $DATA
python 03_rfm_kmeans.py $DATA
python 04_als.py $DATA
python make_report.py
```

To try it without the real data: `python make_test_data.py`, use `test_events.csv`,
then `python make_report.py --test`.

Expected columns: `event_time, event_type, product_id, category_code, price, user_id, user_session`
(the public multi-category store dataset). The app's JSONL events also work.
If it runs out of memory, `export SPARK_MEMORY=5g` or use a smaller sample of users.

## Outputs (`outputs/`, plus PostgreSQL tables with the same names)

| Task | Tables |
|---|---|
| T10 EDA | `eda_*`, `fig_*.png` |
| T16 KPI | `kpi_global`, `kpi_funnel`, `kpi_daily`, `kpi_top_products` |
| T17 segments | `customer_segments`, `segment_profiles` |
| T18 recommendations | `recommendations`, `popular_products` |
| T26 report | `chapitre_analyses_ML.docx` |

## For Tasnime (`GET /recommendations?user_id=&product_id=&limit=`)

- Join `recommendations` on the products table and return full product objects, ordered by `rank`.
- Unknown or anonymous user: return `popular_products`.
- `product_id` (similar products) is not covered by ALS here: filter by the same category.
- The product IDs must be the ones in the shop catalogue. The frontend mock uses `p1`..`p20`,
  which do not exist in the public dataset.
