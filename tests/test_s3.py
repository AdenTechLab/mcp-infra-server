
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError

from mcp_infra_server.aws.s3 import list_s3_buckets


@patch("mcp_infra_server.aws.s3.get_s3_client")
def test_list_s3_buckets(mock_get_s3_client):
    mock_s3 = MagicMock()

    mock_s3.list_buckets.return_value = {
        "Buckets": [
            {
                "Name": "test-bucket-one",
                "CreationDate": datetime(2026, 1, 1, tzinfo=timezone.utc),
            },
            {
                "Name": "test-bucket-two",
                "CreationDate": datetime(2026, 2, 1, tzinfo=timezone.utc),
            },
        ]
    }

    mock_s3.get_bucket_location.side_effect = [
        {"LocationConstraint": "eu-north-1"},
        {"LocationConstraint": None},
    ]

    mock_get_s3_client.return_value = mock_s3

    result = list_s3_buckets()

    assert result["status"] == "success"
    assert result["count"] == 2

    assert result["buckets"][0]["bucket_name"] == "test-bucket-one"
    assert result["buckets"][0]["region"] == "eu-north-1"

    assert result["buckets"][1]["bucket_name"] == "test-bucket-two"
    assert result["buckets"][1]["region"] == "us-east-1"


@patch("mcp_infra_server.aws.s3.get_s3_client")
def test_list_s3_buckets_handles_access_denied(mock_get_s3_client):
    mock_s3 = MagicMock()

    mock_s3.list_buckets.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "User is not authorized",
            }
        },
        "ListBuckets",
    )

    mock_get_s3_client.return_value = mock_s3

    result = list_s3_buckets()

    assert result == {
        "status": "error",
        "error": "AWS rejected the request (AccessDenied).",
    }


@patch("mcp_infra_server.aws.s3.get_s3_client")
def test_list_s3_buckets_handles_missing_credentials(mock_get_s3_client):
    mock_get_s3_client.side_effect = NoCredentialsError()

    result = list_s3_buckets()

    assert result == {
        "status": "error",
        "error": "AWS credentials are unavailable.",
    }


@patch("mcp_infra_server.aws.s3.get_s3_client")
def test_list_s3_buckets_handles_sdk_error(mock_get_s3_client):
    mock_get_s3_client.side_effect = BotoCoreError()

    result = list_s3_buckets()

    assert result == {
        "status": "error",
        "error": "An AWS SDK error occurred.",
    }
