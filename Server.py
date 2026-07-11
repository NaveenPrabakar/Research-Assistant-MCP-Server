from mcp_instance import mcp, start_dashboard_server
import tools  # noqa: F401 — registers all tools

if __name__ == "__main__":
    start_dashboard_server()
    mcp.run()
    # mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)