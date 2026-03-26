import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from mcp_prior_art.config import SEMANTIC_SCHOLAR_BASE_URL, SEMANTIC_SCHOLAR_API_KEY


def _headers() -> dict:
    headers = {}
    if SEMANTIC_SCHOLAR_API_KEY:
        headers["x-api-key"] = SEMANTIC_SCHOLAR_API_KEY
    return headers


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def search_papers(
    query: str,
    fields_of_study: list[str] | None = None,
    year_start: int | None = None,
    year_end: int | None = None,
    min_citation_count: int | None = None,
    max_results: int = 20,
) -> list[dict]:
    params: dict = {
        "query": query,
        "limit": min(max_results, 100),
        "fields": "title,abstract,year,citationCount,url,authors,publicationTypes,externalIds",
    }
    if fields_of_study:
        params["fieldsOfStudy"] = ",".join(fields_of_study)
    if year_start and year_end:
        params["year"] = f"{year_start}-{year_end}"
    elif year_start:
        params["year"] = f"{year_start}-"
    elif year_end:
        params["year"] = f"-{year_end}"
    if min_citation_count:
        params["minCitationCount"] = str(min_citation_count)

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{SEMANTIC_SCHOLAR_BASE_URL}/paper/search",
            params=params,
            headers=_headers(),
        )
        resp.raise_for_status()
        data = resp.json()

    papers = []
    for paper in data.get("data", []):
        papers.append({
            "source": "semantic_scholar",
            "type": "academic_paper",
            "id": paper.get("paperId", ""),
            "title": paper.get("title", ""),
            "abstract": (paper.get("abstract") or "")[:500],
            "year": paper.get("year"),
            "citation_count": paper.get("citationCount", 0),
            "url": paper.get("url", ""),
            "authors": [a.get("name", "") for a in (paper.get("authors") or [])[:5]],
            "external_ids": paper.get("externalIds", {}),
        })
    return papers


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def get_paper(paper_id: str) -> dict:
    fields = "title,abstract,year,citationCount,referenceCount,url,authors,publicationTypes,externalIds,tldr"
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{SEMANTIC_SCHOLAR_BASE_URL}/paper/{paper_id}",
            params={"fields": fields},
            headers=_headers(),
        )
        resp.raise_for_status()
        return resp.json()
