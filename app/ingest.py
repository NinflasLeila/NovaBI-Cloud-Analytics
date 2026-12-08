"""Ingestion : envoie les CSV bruts vers le bucket bronze de MinIO."""
import os
import time
from minio import Minio

client = Minio(
    os.getenv("MINIO_ENDPOINT", "minio:9000"),
    access_key=os.getenv("MINIO_USER", "minioadmin"),
    secret_key=os.getenv("MINIO_PASSWORD", "minioadmin"),
    secure=False,
)

# attendre que MinIO soit prêt
for _ in range(30):
    try:
        client.list_buckets()
        break
    except Exception:
        print("MinIO pas prêt, nouvelle tentative...")
        time.sleep(2)

for bucket in ["bronze", "silver", "gold"]:
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)

for name in ["customers", "sales", "stock"]:
    client.fput_object("bronze", f"{name}/{name}.csv", f"/data/raw/{name}.csv")
    print(f"bronze/{name}/{name}.csv uploadé")
