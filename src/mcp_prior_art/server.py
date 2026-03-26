from fastmcp import FastMCP

from mcp_prior_art.tools.search import (
    search_prior_art,
    search_patents_tool,
    search_academic_papers_tool,
)
from mcp_prior_art.tools.landscape import analyze_landscape
from mcp_prior_art.config import USPTO_API_KEY, EPO_CONSUMER_KEY, SEMANTIC_SCHOLAR_API_KEY

mcp = FastMCP(
    "mcp-prior-art",
    description="AI-powered prior art search and patent landscape analysis",
)


@mcp.tool()
async def search_prior_art_tool(
    invention_description: str,
    key_features: list[str] | None = None,
    cpc_codes: list[str] | None = None,
    date_start: str | None = None,
    date_end: str | None = None,
    include_academic: bool = True,
    max_results: int = 20,
) -> dict:
    """Search for prior art across patents and academic literature given a natural
    language description of an invention. Searches USPTO patents and Semantic Scholar
    academic papers by default. Optionally searches EPO for international patents
    if configured.

    Args:
        invention_description: Natural language description of the invention
        key_features: Specific novel features to focus the search on
        cpc_codes: CPC classification codes to narrow scope (e.g. "H04L")
        date_start: Earliest date (YYYY-MM-DD)
        date_end: Latest date (YYYY-MM-DD)
        include_academic: Also search academic papers. Default true
        max_results: Maximum results per source. Default 20
    """
    return await search_prior_art(
        invention_description=invention_description,
        key_features=key_features,
        cpc_codes=cpc_codes,
        date_start=date_start,
        date_end=date_end,
        include_academic=include_academic,
        max_results=max_results,
    )


@mcp.tool()
async def search_patents(
    query: str,
    field: str = "fulltext",
    assignee: str | None = None,
    cpc_code: str | None = None,
    date_start: str | None = None,
    date_end: str | None = None,
    jurisdiction: str = "US",
    max_results: int = 20,
) -> dict:
    """Search patents by keyword with optional filters.

    Args:
        query: Search query (supports Boolean operators)
        field: Search field - "fulltext", "title", "abstract", or "claims"
        assignee: Filter by assignee/applicant name
        cpc_code: Filter by CPC classification code
        date_start: Filing date start (YYYY-MM-DD)
        date_end: Filing date end (YYYY-MM-DD)
        jurisdiction: "US" for USPTO, "EP"/"WO" for international (requires EPO config)
        max_results: Maximum results. Default 20
    """
    return await search_patents_tool(
        query=query,
        field=field,
        assignee=assignee,
        cpc_code=cpc_code,
        date_start=date_start,
        date_end=date_end,
        jurisdiction=jurisdiction,
        max_results=max_results,
    )


@mcp.tool()
async def search_academic_papers(
    query: str,
    fields_of_study: list[str] | None = None,
    year_start: int | None = None,
    year_end: int | None = None,
    min_citation_count: int | None = None,
    max_results: int = 20,
) -> dict:
    """Search academic papers on Semantic Scholar. Academic publications are
    valid prior art under 35 USC 102.

    Args:
        query: Search query
        fields_of_study: Filter by field (e.g. "Computer Science", "Engineering")
        year_start: Publication year start
        year_end: Publication year end
        min_citation_count: Minimum citation count
        max_results: Maximum results. Default 20
    """
    return await search_academic_papers_tool(
        query=query,
        fields_of_study=fields_of_study,
        year_start=year_start,
        year_end=year_end,
        min_citation_count=min_citation_count,
        max_results=max_results,
    )


@mcp.tool()
async def analyze_patent_landscape(
    technology_description: str,
    cpc_codes: list[str] | None = None,
    date_start: str | None = None,
    date_end: str | None = None,
    max_results: int = 50,
) -> dict:
    """Analyze the patent landscape for a technology area. Returns top patent
    holders, filing trends over time, CPC classification distribution, and
    sample patents.

    Args:
        technology_description: Description of the technology area
        cpc_codes: CPC codes defining the space
        date_start: Analysis window start (YYYY-MM-DD). Default 5 years ago
        date_end: Analysis window end (YYYY-MM-DD). Default today
        max_results: Maximum patents to analyze. Default 50
    """
    return await analyze_landscape(
        technology_description=technology_description,
        cpc_codes=cpc_codes,
        date_start=date_start,
        date_end=date_end,
        max_results=max_results,
    )


@mcp.tool()
async def get_api_status() -> dict:
    """Check which patent data sources are configured and available."""
    return {
        "uspto_ppubs": {"status": "available", "auth_required": False},
        "uspto_odp": {
            "status": "available" if USPTO_API_KEY else "not configured",
            "auth_required": True,
            "setup": "Register at data.uspto.gov for free API key",
        },
        "epo_ops": {
            "status": "available" if EPO_CONSUMER_KEY else "not configured",
            "auth_required": True,
            "setup": "Register at developers.epo.org for free OAuth2 credentials",
        },
        "semantic_scholar": {
            "status": "available (rate-limited)" if not SEMANTIC_SCHOLAR_API_KEY else "available",
            "auth_required": False,
            "note": "Works without key. Optional key increases rate limits.",
        },
    }


def main():
    mcp.run()


if __name__ == "__main__":
    main()
