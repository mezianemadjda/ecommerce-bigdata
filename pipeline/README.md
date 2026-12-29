# Pipeline Big Data et environnement (Yanis)

## Démarrer (Docker Desktop installé)

```bash
docker compose up -d --build                                   # PostgreSQL + Spark + API
docker compose exec spark python pipeline/download.py          # une seule fois
docker compose exec spark bash pipeline/run_pipeline.sh        # échantillon 5 % + ETL + ingestion
```

Sur 8 Go de RAM, donner au moins 5 Go à Docker. En cas de manque de mémoire :
`bash pipeline/run_pipeline.sh 2` (2 % des utilisateurs).

Sorties : `data/lake/events/` (Parquet), `data/stats/` (volumes), `data/rejects/`.

## Analyses (Hiba)

```bash
docker compose exec -w /work/analytics spark python 01_eda.py /work/data/lake/events/source=public
```
Même chose pour `02` à `04`.

**Pour le rapport, lire `source=public` seulement.** Les événements de la boutique datent de 2026
et le jeu public de 2019 : mélangés, la récence du RFM est fausse (environ 2 600 jours).
La boutique se lit à part avec `/work/data/lake/events/source=app`.

## Événements de la boutique

- Avec l'API : mettre `VITE_API_MODE=http` dans `frontend/.env`, ou envoyer des `POST /events`.
  Attention : l'API provisoire n'a pas de catalogue, la boutique ne s'affiche pas dans ce mode.
- En mode mock : dans la console du navigateur (F12), ce code télécharge le fichier,
  à placer ensuite dans `data/incoming/` :

```js
const a = document.createElement('a');
a.href = URL.createObjectURL(new Blob([JSON.parse(localStorage.getItem('mock_events')).map(JSON.stringify).join('\n')]));
a.download = 'events-mock.jsonl'; a.click();
```
