
import pytest
from fastmcp import Client

from mcp_infra_server.server import mcp


@pytest.mark.asyncio
async def test_live_s3_discovery():
    async with Client(mcp) as client:
        result = await client.call_tool("list_s3_buckets", {})

        assert result.data["status"] == "success"
        assert isinstance(result.data["buckets"], list)

        print(result.data)
