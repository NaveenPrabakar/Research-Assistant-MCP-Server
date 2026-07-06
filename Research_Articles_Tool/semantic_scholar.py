from dataclasses import dataclass
from typing import Optional

import requests

BASE_URL = "https://api.semanticscholar.org/graph/v1"


@dataclass
class Paper:
    paper_id: str
    title: str
    abstract: Optional[str]
    authors: list[str]
    year: Optional[int]
    citations: int
    venue: Optional[str]
    url: Optional[str]
    pdf: Optional[str]


def search_papers(query: str, limit: int = 3) -> list[Paper]:
    response = requests.get(
        f"{BASE_URL}/paper/search",
        params={
            "query": query,
            "limit": limit,
            "fields": ",".join([
                "paperId",
                "title",
                "abstract",
                "authors",
                "year",
                "citationCount",
                "venue",
                "url",
                "openAccessPdf",
            ]),
        },
        timeout=30,
    )
    response.raise_for_status()

    papers: list[Paper] = []
    for item in response.json().get("data", []):
        papers.append(
            Paper(
                paper_id=item.get("paperId"),
                title=item.get("title"),
                abstract=item.get("abstract"),
                authors=[a.get("name") for a in item.get("authors", []) if a.get("name")],
                year=item.get("year"),
                citations=item.get("citationCount", 0),
                venue=item.get("venue"),
                url=item.get("url"),
                pdf=(item.get("openAccessPdf") or {}).get("url"),
            )
        )
    return papers
