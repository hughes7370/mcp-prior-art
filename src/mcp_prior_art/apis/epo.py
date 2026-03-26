import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from mcp_prior_art.config import EPO_CONSUMER_KEY, EPO_CONSUMER_SECRET, EPO_AUTH_URL, EPO_OPS_BASE_URL

_access_token: str | None = None


def is_configured() -> bool:
    return bool(EPO_CONSUMER_KEY and EPO_CONSUMER_SECRET)


async def _get_token() -> str:
    global _access_token
    if _access_token:
        return _access_token

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            EPO_AUTH_URL,
            data={"grant_type": "client_credentials"},
            auth=(EPO_CONSUMER_KEY, EPO_CONSUMER_SECRET),
        )
        resp.raise_for_status()
        _access_token = resp.json()["access_token"]
        return _access_token


def _parse_ops_results(data: dict) -> list[dict]:
    """Parse EPO OPS search results into a flat list."""
    patents = []
    results = data.get("ops:world-patent-data", {}).get("ops:biblio-search", {})
    search_result = results.get("ops:search-result", {})
    docs = search_result.get("exchange-documents", [])
    if isinstance(docs, dict):
        docs = [docs]

    for doc_wrapper in docs:
        doc = doc_wrapper.get("exchange-document", {})
        bib = doc.get("bibliographic-data", {})

        title_data = bib.get("invention-title", "")
        if isinstance(title_data, list):
            title = next((t.get("$", "") for t in title_data if t.get("@lang") == "en"), "")
        elif isinstance(title_data, dict):
            title = title_data.get("$", "")
        else:
            title = str(title_data)

        doc_id = bib.get("publication-reference", {}).get("document-id", [])
        if isinstance(doc_id, list):
            id_parts = {d.get("@document-id-type", ""): d for d in doc_id}
            epodoc = id_parts.get("epodoc", {})
            pub_number = epodoc.get("doc-number", {}).get("$", "")
            pub_date = epodoc.get("date", {}).get("$", "")
        else:
            pub_number = ""
            pub_date = ""

        abstract_data = doc.get("abstract", "")
        if isinstance(abstract_data, list):
            abstract = next(
                (a.get("p", {}).get("$", "") for a in abstract_data if a.get("@lang") == "en"),
                "",
            )
        elif isinstance(abstract_data, dict):
            p = abstract_data.get("p", "")
            abstract = p.get("$", "") if isinstance(p, dict) else str(p)
        else:
            abstract = ""

        applicants = bib.get("parties", {}).get("applicants", {}).get("applicant", [])
        if isinstance(applicants, dict):
            applicants = [applicants]
        assignee = ""
        for app in applicants:
            name = app.get("applicant-name", {}).get("name", {})
            if isinstance(name, dict):
                assignee = name.get("$", "")
            else:
                assignee = str(name)
            if assignee:
                break

        patents.append({
            "source": "epo_ops",
            "type": "patent",
            "id": pub_number,
            "title": title,
            "abstract": abstract[:500],
            "date": pub_date,
            "assignee": assignee,
        })

    return patents


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def search_patents(
    query: str,
    cpc_code: str | None = None,
    date_start: str | None = None,
    date_end: str | None = None,
    max_results: int = 20,
) -> list[dict]:
    """Search EPO OPS for international patents."""
    if not is_configured():
        return []

    token = await _get_token()

    cql_parts = [f'txt="{query}"']
    if cpc_code:
        cql_parts.append(f'cl="{cpc_code}"')
    if date_start:
        cql_parts.append(f'pd>={date_start.replace("-", "")}')
    if date_end:
        cql_parts.append(f'pd<={date_end.replace("-", "")}')

    cql = " and ".join(cql_parts)

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{EPO_OPS_BASE_URL}/rest-services/published-data/search",
            params={"q": cql, "Range": f"1-{min(max_results, 25)}"},
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
        )
        if resp.status_code == 404:
            return []
        resp.raise_for_status()
        return _parse_ops_results(resp.json())
