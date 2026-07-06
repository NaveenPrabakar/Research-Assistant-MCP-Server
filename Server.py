from mcp_instance import mcp
import tools  # noqa: F401 — registers all tools

if __name__ == "__main__":
    mcp.run()
    #mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)