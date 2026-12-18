from unittest.mock import MagicMock, patch

from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError

from mcp_infra_server.aws.ec2 import list_ec2_instances


@patch("mcp_infra_server.aws.ec2.get_ec2_client")
def test_list_ec2_instances(mock_get_ec2_client):
    mock_ec2 = MagicMock()
    mock_paginator = MagicMock()

    mock_paginator.paginate.return_value = [
        {
            "Reservations": [
                {
                    "Instances": [
                        {
                            "InstanceId": "i-11111111111111111",
                            "InstanceType": "t3.micro",
                            "State": {"Name": "running"},
                            "Placement": {"AvailabilityZone": "eu-north-1a"},
                            "PrivateIpAddress": "10.0.1.10",
                        }
                    ]
                }
            ]
        },
        {
            "Reservations": [
                {
                    "Instances": [
                        {
                            "InstanceId": "i-22222222222222222",
                            "InstanceType": "t3.small",
                            "State": {"Name": "stopped"},
                            "Placement": {"AvailabilityZone": "eu-north-1b"},
                            "PrivateIpAddress": "10.0.2.10",
                        }
                    ]
                }
            ]
        },
    ]

    mock_ec2.get_paginator.return_value = mock_paginator
    mock_get_ec2_client.return_value = mock_ec2

    result = list_ec2_instances()

    assert result["status"] == "success"
    assert result["count"] == 2

    assert result["instances"][0]["instance_id"] == "i-11111111111111111"
    assert result["instances"][0]["state"] == "running"

    assert result["instances"][1]["instance_id"] == "i-22222222222222222"
    assert result["instances"][1]["state"] == "stopped"

    mock_ec2.get_paginator.assert_called_once_with("describe_instances")
    mock_paginator.paginate.assert_called_once_with()


@patch("mcp_infra_server.aws.ec2.get_ec2_client")
def test_list_ec2_instances_handles_access_denied(mock_get_ec2_client):
    mock_ec2 = MagicMock()

    mock_ec2.get_paginator.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "User is not authorized",
            }
        },
        "DescribeInstances",
    )

    mock_get_ec2_client.return_value = mock_ec2

    result = list_ec2_instances()

    assert result == {
        "status": "error",
        "error": "AWS rejected the request (AccessDenied).",
    }


@patch("mcp_infra_server.aws.ec2.get_ec2_client")
def test_list_ec2_instances_handles_missing_credentials(mock_get_ec2_client):
    mock_get_ec2_client.side_effect = NoCredentialsError()

    result = list_ec2_instances()

    assert result == {
        "status": "error",
        "error": "AWS credentials are unavailable.",
    }


@patch("mcp_infra_server.aws.ec2.get_ec2_client")
def test_list_ec2_instances_handles_sdk_error(mock_get_ec2_client):
    mock_get_ec2_client.side_effect = BotoCoreError()

    result = list_ec2_instances()

    assert result == {
        "status": "error",
        "error": "An AWS SDK error occurred.",
    }
