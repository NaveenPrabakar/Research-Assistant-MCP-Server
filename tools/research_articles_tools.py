from typing import List

from mcp_instance import mcp
from Research_Articles_Tool.semantic_scholar import Paper, searchPapers as searchPapersImpl


@mcp.tool()
def searchPapers(query: str, limit: int = 10) -> List[Paper]:
    """Search Semantic Scholar for research papers."""
    return searchPapersImpl(query, limit=limit)
