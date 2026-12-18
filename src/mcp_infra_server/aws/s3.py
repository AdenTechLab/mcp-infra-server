import boto3
from botocore.exceptions import (
    BotoCoreError,
    ClientError,
    NoCredentialsError,
)


def get_s3_client():
    """Create an AWS S3 client."""
    return boto3.client("s3")


def list_s3_buckets() -> dict:
    """List S3 buckets accessible to the configured AWS identity."""

    try:
        s3 = get_s3_client()
        response = s3.list_buckets()

        buckets = []

        for bucket in response.get("Buckets", []):
            bucket_name = bucket["Name"]

            try:
                location = s3.get_bucket_location(Bucket=bucket_name)

                region = location.get("LocationConstraint") or "us-east-1"

            except ClientError:
                region = "unknown"

            buckets.append(
                {
                    "bucket_name": bucket_name,
                    "creation_date": (
                        bucket.get("CreationDate").isoformat()
                        if bucket.get("CreationDate")
                        else None
                    ),
                    "region": region,
                }
            )

        return {
            "status": "success",
            "count": len(buckets),
            "buckets": buckets,
        }

    except NoCredentialsError:
        return {
            "status": "error",
            "error": "AWS credentials are unavailable.",
        }

    except ClientError as exc:
        error_code = exc.response["Error"]["Code"]

        return {
            "status": "error",
            "error": f"AWS rejected the request ({error_code}).",
        }

    except BotoCoreError:
        return {
            "status": "error",
            "error": "An AWS SDK error occurred.",
        }
