from unittest.mock import MagicMock, patch

from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError

from mcp_infra_server.aws.identity import get_aws_identity


@patch("mcp_infra_server.aws.identity.boto3.client")
def test_get_aws_identity(mock_boto_client):
    mock_sts = MagicMock()
    mock_sts.get_caller_identity.return_value = {
        "Account": "123456789012",
        "Arn": "arn:aws:iam::123456789012:user/test-user",
        "UserId": "AIDATESTUSER",
    }

    mock_boto_client.return_value = mock_sts

    result = get_aws_identity()

    assert result["account"] == "123456789012"
    assert result["arn"] == "arn:aws:iam::123456789012:user/test-user"
    assert result["user_id"] == "AIDATESTUSER"

    mock_boto_client.assert_called_once_with("sts")


@patch("mcp_infra_server.aws.identity.boto3.client")
def test_get_aws_identity_handles_missing_credentials(mock_boto_client):
    mock_boto_client.side_effect = NoCredentialsError()

    result = get_aws_identity()

    assert result == {
        "status": "error",
        "error": "AWS credentials are unavailable.",
    }


@patch("mcp_infra_server.aws.identity.boto3.client")
def test_get_aws_identity_handles_access_denied(mock_boto_client):
    mock_sts = MagicMock()

    mock_sts.get_caller_identity.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "User is not authorized",
            }
        },
        "GetCallerIdentity",
    )

    mock_boto_client.return_value = mock_sts

    result = get_aws_identity()

    assert result == {
        "status": "error",
        "error": "AWS rejected the request (AccessDenied).",
    }


@patch("mcp_infra_server.aws.identity.boto3.client")
def test_get_aws_identity_handles_sdk_error(mock_boto_client):
    mock_boto_client.side_effect = BotoCoreError()

    result = get_aws_identity()

    assert result == {
        "status": "error",
        "error": "An AWS SDK error occurred.",
    }
