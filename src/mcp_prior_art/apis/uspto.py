import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from mcp_prior_art.config import PPUBS_BASE_URL, USPTO_API_KEY, USPTO_ODP_BASE_URL


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def search_ppubs(
    query: str,
    max_results: int = 20,
    start: int = 0,
) -> list[dict]:
    """Search USPTO Patent Public Search (PPUBS) full-text database."""
    payload = {
        "searchText": query,
        "fq": [],
        "fl": "*",
        "mm": "100%",
        "df": "patentTitle",
        "facet": False,
        "sort": "score desc",
        "start": start,
        "rows": min(max_results, 50),
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            PPUBS_BASE_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
        )
        resp.raise_for_status()
        data = resp.json()

    patents = []
    for doc in data.get("patents", []):
        patents.append({
            "source": "uspto_ppubs",
            "type": "patent",
            "id": doc.get("patentNumber", doc.get("publicationReferenceDocumentNumber", "")),
            "title": doc.get("patentTitle", doc.get("inventionTitle", "")),
            "abstract": (doc.get("abstractHtml", doc.get("abstract", "")) or "")[:500],
            "date": doc.get("datePublished", doc.get("publicationDate", "")),
            "assignee": doc.get("assigneeEntityName", doc.get("applicantName", "")),
            "inventors": doc.get("inventorName", ""),
            "patent_type": doc.get("patentType", ""),
            "cpc_codes": doc.get("cpcInventiveFlattened", ""),
        })
    return patents


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def search_fulltext(
    query: str,
    field: str = "fulltext",
    date_start: str | None = None,
    date_end: str | None = None,
    assignee: str | None = None,
    cpc_code: str | None = None,
    max_results: int = 20,
) -> list[dict]:
    """Build and run a structured PPUBS query with field codes."""
    parts = []

    field_map = {
        "fulltext": query,
        "title": f"TI/({query})",
        "abstract": f"AB/({query})",
        "claims": f"CL/({query})",
    }
    parts.append(field_map.get(field, query))

    if assignee:
        parts.append(f"AN/({assignee})")
    if cpc_code:
        parts.append(f"CPC/({cpc_code})")
    if date_start:
        date_range = f"ISD/{date_start.replace('-', '')}->{'99991231' if not date_end else date_end.replace('-', '')}"
        parts.append(date_range)

    search_text = " AND ".join(parts)
    return await search_ppubs(search_text, max_results=max_results)


async def get_patent_odp(patent_number: str) -> dict | None:
    """Get patent details from USPTO Open Data Portal (requires API key)."""
    if not USPTO_API_KEY:
        return None

    clean = patent_number.replace("US", "").replace(",", "").replace(" ", "")

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{USPTO_ODP_BASE_URL}/api/v1/patent/applications/{clean}",
            headers={
                "X-API-Key": USPTO_API_KEY,
                "Accept": "application/json",
            },
        )
        if resp.status_code == 200:
            return resp.json()
    return None
