
from fastmcp import FastMCP

from mcp_infra_server.aws.ec2 import list_ec2_instances
from mcp_infra_server.aws.identity import get_aws_identity
from mcp_infra_server.aws.s3 import list_s3_buckets
from mcp_infra_server.tools.health import health_check


mcp = FastMCP(
    name="mcp-infra-server",
    instructions=(
        "An AWS infrastructure management server. "
        "Provides controlled tools for inspecting cloud infrastructure."
    ),
)

mcp.tool(health_check)
mcp.tool(get_aws_identity)
mcp.tool(list_ec2_instances)
mcp.tool(list_s3_buckets)


if __name__ == "__main__":
    mcp.run()
