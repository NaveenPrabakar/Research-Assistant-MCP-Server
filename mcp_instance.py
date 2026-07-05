from fastmcp import FastMCP
from fastmcp.utilities.types import Image
from mcp.types import Icon

icon_data_uri = Image(path=r"C:\Users\nvnpr\OneDrive\Pictures\Screenshots\Screenshot 2026-07-05 113015.png").to_data_uri()

mcp = FastMCP(
    name="Research Assistant",
    icons=[Icon(src=icon_data_uri, mimeType="image/png", sizes=["48x48"])],
)