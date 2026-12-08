# Retail data pipeline (simple)

```
generate_data.py -> CSV -> ingest.py -> MinIO (bronze)
   -> PySpark (master + worker) -> MinIO (silver, gold)
   -> Postgres (star schema) -> Superset
```

## Lancer
```bash
docker compose up --build
```
Tout s'enchaîne automatiquement : génération -> ingestion -> ETL Spark.
Le premier build est long (téléchargement des jars Spark).

## Interfaces
| Service | URL | Identifiants |
|---|---|---|
| MinIO | http://localhost:9001 | minioadmin / minioadmin |
| Spark master | http://localhost:8080 | - |
| Superset | http://localhost:8088 | admin / admin |
| Postgres | localhost:5432 | postgres / postgres (base `warehouse`) |

## Connecter Superset à Postgres
Settings > Database Connections > + Database > PostgreSQL, URI :
```
postgresql+psycopg2://postgres:postgres@postgres:5432/warehouse
```
Puis Datasets : `fact_sales`, `dim_customer`, `dim_product`, `dim_date`, `fact_stock`.

## Star schema
`fact_sales` et `fact_stock` sont reliés à `dim_date` (date_key), `dim_product` (product_id)
et `dim_customer` (customer_id, ventes uniquement).

## Relancer l'ETL
```bash
docker compose up generator ingestion spark-job
```
(les tables Postgres sont tronquées puis rechargées)
