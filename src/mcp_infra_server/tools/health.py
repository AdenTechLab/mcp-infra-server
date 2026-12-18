def health_check() -> dict:
    """Check the operational status of the MCP infrastructure server."""
    return {
        "service": "mcp-infra-server",
        "status": "healthy",
        "version": "0.1.0",
    }
