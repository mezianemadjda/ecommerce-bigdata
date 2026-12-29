# Commerce Électronique dans le Big Data

Team project. Planning: [docs/planning.html](docs/planning.html) (open in a browser).

## Structure

- `frontend/` — Vite + React app. See [frontend/README.md](frontend/README.md).
- `pipeline/` — Spark pipeline and Docker environment. See [pipeline/README.md](pipeline/README.md).
- `backend/` — temporary events API, to be replaced by the FastAPI backend.
- `analytics/` — Spark analyses: KPIs, segmentation, recommendations. See [analytics/README.md](analytics/README.md).
- `dashboard/` — Power BI files and setup guide. See [dashboard/README.md](dashboard/README.md).
- `docs/` — project planning, [requirements](docs/exigences.md), [scope](docs/cadrage.md), [frontend guide](docs/guide-frontend.md), [event schema](docs/schemas/EVENTS.md), report.

The full FastAPI backend (authentication, catalogue, orders) is planned but not in this repository yet.

## Team

| Member | Role |
|---|---|
| Celine | Group leader: coordination, requirements, dashboard, report |
| Majda | Frontend and presentation |
| Tasnime | Backend, database and integration |
| Yanis | Big Data pipeline and environment |
| Hiba | Data analysis and machine learning |

## Contributing

1. `git pull` before starting work.
2. Create a branch: `git checkout -b feature/<name>`.
3. Commit, push, open a pull request to `main`.

Rules:

- One branch per topic; no direct push to `main`.
- Start commit messages with the task number, e.g. `T03 : ajouter les exigences`.
- Ask one teammate to review the pull request before merging.
- Never commit raw datasets, `.env` files or passwords.