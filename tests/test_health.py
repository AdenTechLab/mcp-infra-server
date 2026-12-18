from mcp_infra_server.tools.health import health_check


def test_health_check():
    result = health_check()

    assert result["service"] == "mcp-infra-server"
    assert result["status"] == "healthy"
    assert result["version"] == "0.1.0"
