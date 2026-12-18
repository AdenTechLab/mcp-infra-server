
import pytest
from fastmcp import Client

from mcp_infra_server.server import mcp


@pytest.mark.asyncio
async def test_live_ec2_discovery():
    async with Client(mcp) as client:
        result = await client.call_tool("list_ec2_instances", {})

        assert result.data["status"] == "success"

        print(result.data)
