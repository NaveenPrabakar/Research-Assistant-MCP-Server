from fastmcp import FastMCP
from mcp.types import Icon
from fastmcp.utilities.types import Image

icon_data_uri = None
if Image is not None:
    try:
        icon_data_uri = Image(path=".Image/logo.png").to_data_uri()
    except Exception:
        icon_data_uri = None

mcp = FastMCP(
    name="Research Assistant",
    icons=[Icon(src=icon_data_uri, mimeType="image/png", sizes=["48x48"])] if icon_data_uri else [],
)