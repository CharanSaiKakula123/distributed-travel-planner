"""
Upload the curated travel dataset to MinIO object storage.
MinIO provides S3-compatible object storage for storing the source dataset.
"""

import json
import os
from minio import Minio


def get_client():
    """Create a MinIO client using environment variables."""
    return Minio(
        f"{os.getenv('MINIO_HOST', 'localhost')}:{os.getenv('MINIO_PORT', '9000')}",
        access_key=os.getenv("MINIO_ROOT_USER", "minioadmin"),
        secret_key=os.getenv("MINIO_ROOT_PASSWORD", "minioadmin"),
        secure=False,
    )


def ensure_bucket(client, bucket_name):
    """Create the bucket if it doesn't exist."""
    found = client.bucket_exists(bucket_name)
    if not found:
        client.make_bucket(bucket_name)
        print(f"Created bucket: {bucket_name}")
    else:
        print(f"Bucket already exists: {bucket_name}")


def upload_dataset(client, bucket_name, file_path, object_name):
    """Upload the dataset JSON file to MinIO."""
    client.fput_object(bucket_name, object_name, file_path)
    print(f"Uploaded {file_path} to bucket '{bucket_name}' as '{object_name}'")


def main():
    bucket_name = os.getenv("MINIO_BUCKET", "travel-datasets")
    file_path = os.path.join(os.path.dirname(__file__), "..", "database", "datasets", "travel_data.json")
    object_name = "travel_data.json"

    client = get_client()
    ensure_bucket(client, bucket_name)
    upload_dataset(client, bucket_name, file_path, object_name)


if __name__ == "__main__":
    main()
