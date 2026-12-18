from unittest.mock import MagicMock, patch

import pytest
from fastmcp import Client

from mcp_infra_server.server import mcp


@pytest.mark.asyncio
async def test_mcp_server_exposes_health_check():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        tool_names = [tool.name for tool in tools]

        assert "health_check" in tool_names


@pytest.mark.asyncio
async def test_mcp_server_exposes_aws_identity():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        tool_names = [tool.name for tool in tools]

        assert "get_aws_identity" in tool_names


@pytest.mark.asyncio
async def test_mcp_server_exposes_ec2_discovery():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        tool_names = [tool.name for tool in tools]

        assert "list_ec2_instances" in tool_names


@pytest.mark.asyncio
async def test_mcp_client_can_call_health_check():
    async with Client(mcp) as client:
        result = await client.call_tool("health_check", {})

        assert result.data == {
            "service": "mcp-infra-server",
            "status": "healthy",
            "version": "0.1.0",
        }


@pytest.mark.asyncio
async def test_mcp_client_can_call_aws_identity():
    with patch("mcp_infra_server.aws.identity.boto3.client") as mock_boto_client:
        mock_sts = MagicMock()
        mock_sts.get_caller_identity.return_value = {
            "Account": "123456789012",
            "Arn": "arn:aws:iam::123456789012:user/test-user",
            "UserId": "AIDATESTUSER",
        }
        mock_boto_client.return_value = mock_sts

        async with Client(mcp) as client:
            result = await client.call_tool("get_aws_identity", {})

        assert result.data == {
            "status": "success",
            "account": "123456789012",
            "arn": "arn:aws:iam::123456789012:user/test-user",
            "user_id": "AIDATESTUSER",
        }


@pytest.mark.asyncio
async def test_mcp_client_can_call_ec2_discovery():
    with patch("mcp_infra_server.aws.ec2.get_ec2_client") as mock_get_ec2_client:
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
            }
        ]

        mock_ec2.get_paginator.return_value = mock_paginator
        mock_get_ec2_client.return_value = mock_ec2

        async with Client(mcp) as client:
            result = await client.call_tool("list_ec2_instances", {})

        assert result.data["status"] == "success"
        assert result.data["count"] == 1
        assert result.data["instances"][0]["instance_id"] == "i-11111111111111111"

@pytest.mark.asyncio
async def test_mcp_server_exposes_s3_discovery():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        tool_names = [tool.name for tool in tools]

        assert "list_s3_buckets" in tool_names


@pytest.mark.asyncio
async def test_mcp_client_can_call_s3_discovery():
    with patch(
        "mcp_infra_server.aws.s3.get_s3_client"
    ) as mock_get_s3_client:
        mock_s3 = MagicMock()
        mock_s3.list_buckets.return_value = {
            "Buckets": []
        }
        mock_s3.get_bucket_location.return_value = {
            "LocationConstraint": "eu-north-1"
        }

        mock_get_s3_client.return_value = mock_s3

        async with Client(mcp) as client:
            result = await client.call_tool("list_s3_buckets", {})

        assert result.data == {
            "status": "success",
            "count": 0,
            "buckets": [],
        }
