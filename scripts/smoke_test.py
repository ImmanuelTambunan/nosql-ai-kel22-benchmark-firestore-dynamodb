"""
Smoke test for Kelompok 22 NoSQL AI Benchmark Environment.
Verifies connectivity and basic CRUD (Create, Read, Update, Delete) against:
  1. Amazon DynamoDB Local  (default: http://dynamodb-local:8000)
  2. Firebase Firestore Emulator (default: firestore-emulator:8080)
"""

import os
import time
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError
from google.auth.credentials import AnonymousCredentials
from google.cloud import firestore


def test_dynamodb() -> None:
    endpoint = os.getenv("DYNAMODB_ENDPOINT", "http://localhost:8000")
    print(f"[DynamoDB] Connecting to {endpoint} ...")

    ddb = boto3.resource(
        "dynamodb",
        endpoint_url=endpoint,
        region_name=os.getenv("AWS_DEFAULT_REGION", "ap-southeast-1"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "dummy"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "dummy"),
    )

    table_name = "smoke_test_arxiv"
    try:
        table = ddb.create_table(
            TableName=table_name,
            KeySchema=[{"AttributeName": "paper_id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "paper_id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        table.wait_until_exists()
    except ClientError as exc:
        if exc.response["Error"]["Code"] == "ResourceInUseException":
            table = ddb.Table(table_name)
        else:
            raise

    t0 = time.perf_counter()
    # Create
    table.put_item(
        Item={
            "paper_id": "2401.00001",
            "title": "Smoke Test Paper for AI Benchmark",
            "primary_category": "cs.AI",
            "year": 2024,
            "version_count": 1,
            "embedding_sample": [Decimal("0.125"), Decimal("-0.432"), Decimal("0.881")],
        }
    )
    # Read
    resp = table.get_item(Key={"paper_id": "2401.00001"})
    assert resp["Item"]["primary_category"] == "cs.AI", "DynamoDB read mismatch"
    # Update
    table.update_item(
        Key={"paper_id": "2401.00001"},
        UpdateExpression="SET version_count = :v",
        ExpressionAttributeValues={":v": 2},
    )
    updated = table.get_item(Key={"paper_id": "2401.00001"})
    assert int(updated["Item"]["version_count"]) == 2, "DynamoDB update mismatch"
    # Delete
    table.delete_item(Key={"paper_id": "2401.00001"})
    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"[DynamoDB] PASS — CRUD verified in {elapsed_ms:.2f} ms")


def test_firestore() -> None:
    host = os.getenv("FIRESTORE_EMULATOR_HOST", "localhost:8080")
    project_id = os.getenv("FIRESTORE_PROJECT_ID", "demo-kel22-benchmark")
    os.environ["FIRESTORE_EMULATOR_HOST"] = host
    print(f"[Firestore] Connecting to {host} (project={project_id}) ...")

    client = firestore.Client(project=project_id, credentials=AnonymousCredentials())
    doc_ref = client.collection("smoke_test_arxiv").document("2401.00001")

    t0 = time.perf_counter()
    # Create
    doc_ref.set(
        {
            "paper_id": "2401.00001",
            "title": "Smoke Test Paper for AI Benchmark",
            "primary_category": "cs.AI",
            "year": 2024,
            "version_count": 1,
            "embedding_sample": [0.125, -0.432, 0.881],
        }
    )
    # Read
    snap = doc_ref.get()
    assert snap.exists and snap.to_dict()["primary_category"] == "cs.AI", "Firestore read mismatch"
    # Update
    doc_ref.update({"version_count": 2})
    updated = doc_ref.get()
    assert updated.to_dict()["version_count"] == 2, "Firestore update mismatch"
    # Delete
    doc_ref.delete()
    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"[Firestore] PASS — CRUD verified in {elapsed_ms:.2f} ms")


if __name__ == "__main__":
    print("=== Kelompok 22 Benchmark Environment Smoke Test ===")
    test_dynamodb()
    test_firestore()
    print("=== ALL CHECKS PASSED ===")
