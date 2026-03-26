from mcp_prior_art.apis import semantic_scholar, uspto, epo


async def search_prior_art(
    invention_description: str,
    key_features: list[str] | None = None,
    cpc_codes: list[str] | None = None,
    date_start: str | None = None,
    date_end: str | None = None,
    include_academic: bool = True,
    max_results: int = 20,
) -> dict:
    """Search for prior art across patents and academic literature."""
    results = []
    sources_searched = []

    # Search USPTO PPUBS (always available)
    try:
        ppubs_results = await uspto.search_fulltext(
            query=invention_description,
            date_start=date_start,
            date_end=date_end,
            cpc_code=cpc_codes[0] if cpc_codes else None,
            max_results=max_results,
        )
        results.extend(ppubs_results)
        sources_searched.append("USPTO Patent Public Search")
    except Exception as e:
        sources_searched.append(f"USPTO PPUBS (error: {e})")

    # Search key features separately for broader coverage
    if key_features:
        for feature in key_features[:3]:
            try:
                feature_results = await uspto.search_fulltext(
                    query=feature,
                    date_start=date_start,
                    date_end=date_end,
                    max_results=5,
                )
                results.extend(feature_results)
            except Exception:
                pass

    # Search EPO OPS if configured
    if epo.is_configured():
        try:
            epo_results = await epo.search_patents(
                query=invention_description[:200],
                cpc_code=cpc_codes[0] if cpc_codes else None,
                date_start=date_start,
                date_end=date_end,
                max_results=max_results,
            )
            results.extend(epo_results)
            sources_searched.append("EPO Open Patent Services")
        except Exception as e:
            sources_searched.append(f"EPO OPS (error: {e})")

    # Search Semantic Scholar for academic prior art
    if include_academic:
        try:
            papers = await semantic_scholar.search_papers(
                query=invention_description,
                max_results=max_results,
            )
            results.extend(papers)
            sources_searched.append("Semantic Scholar")
        except Exception as e:
            sources_searched.append(f"Semantic Scholar (error: {e})")

        if key_features:
            for feature in key_features[:2]:
                try:
                    feature_papers = await semantic_scholar.search_papers(
                        query=feature,
                        max_results=5,
                    )
                    results.extend(feature_papers)
                except Exception:
                    pass

    # Deduplicate by title similarity
    seen_titles = set()
    unique_results = []
    for r in results:
        title_key = r.get("title", "").lower().strip()[:80]
        if title_key and title_key not in seen_titles:
            seen_titles.add(title_key)
            unique_results.append(r)

    return {
        "query": invention_description,
        "key_features": key_features or [],
        "sources_searched": sources_searched,
        "total_results": len(unique_results),
        "results": unique_results[:max_results * 2],
    }


async def search_patents_tool(
    query: str,
    field: str = "fulltext",
    assignee: str | None = None,
    cpc_code: str | None = None,
    date_start: str | None = None,
    date_end: str | None = None,
    jurisdiction: str = "US",
    max_results: int = 20,
) -> dict:
    """Search patents by keyword with optional filters."""
    results = []
    sources = []

    if jurisdiction == "US" or not epo.is_configured():
        patents = await uspto.search_fulltext(
            query=query,
            field=field,
            assignee=assignee,
            cpc_code=cpc_code,
            date_start=date_start,
            date_end=date_end,
            max_results=max_results,
        )
        results.extend(patents)
        sources.append("USPTO PPUBS")

    if jurisdiction != "US" and epo.is_configured():
        epo_patents = await epo.search_patents(
            query=query,
            cpc_code=cpc_code,
            date_start=date_start,
            date_end=date_end,
            max_results=max_results,
        )
        results.extend(epo_patents)
        sources.append("EPO OPS")

    return {
        "query": query,
        "jurisdiction": jurisdiction,
        "sources_searched": sources,
        "total_results": len(results),
        "results": results,
    }


async def search_academic_papers_tool(
    query: str,
    fields_of_study: list[str] | None = None,
    year_start: int | None = None,
    year_end: int | None = None,
    min_citation_count: int | None = None,
    max_results: int = 20,
) -> dict:
    """Search academic papers on Semantic Scholar."""
    papers = await semantic_scholar.search_papers(
        query=query,
        fields_of_study=fields_of_study,
        year_start=year_start,
        year_end=year_end,
        min_citation_count=min_citation_count,
        max_results=max_results,
    )

    return {
        "query": query,
        "source": "Semantic Scholar",
        "total_results": len(papers),
        "results": papers,
    }
