from mcp_prior_art.apis import uspto, epo


async def analyze_landscape(
    technology_description: str,
    cpc_codes: list[str] | None = None,
    date_start: str | None = None,
    date_end: str | None = None,
    max_results: int = 50,
) -> dict:
    """Analyze the patent landscape for a technology area."""
    all_patents = []
    sources = []

    # Search USPTO
    try:
        us_patents = await uspto.search_fulltext(
            query=technology_description,
            date_start=date_start,
            date_end=date_end,
            cpc_code=cpc_codes[0] if cpc_codes else None,
            max_results=max_results,
        )
        all_patents.extend(us_patents)
        sources.append("USPTO PPUBS")
    except Exception as e:
        sources.append(f"USPTO PPUBS (error: {e})")

    # Search EPO if configured
    if epo.is_configured():
        try:
            intl_patents = await epo.search_patents(
                query=technology_description[:200],
                cpc_code=cpc_codes[0] if cpc_codes else None,
                date_start=date_start,
                date_end=date_end,
                max_results=25,
            )
            all_patents.extend(intl_patents)
            sources.append("EPO OPS")
        except Exception as e:
            sources.append(f"EPO OPS (error: {e})")

    # Aggregate by assignee
    assignee_counts: dict[str, list[dict]] = {}
    for patent in all_patents:
        assignee = patent.get("assignee", "Unknown")
        if not assignee:
            assignee = "Unknown"
        if assignee not in assignee_counts:
            assignee_counts[assignee] = []
        assignee_counts[assignee].append(patent)

    top_assignees = sorted(
        [
            {
                "name": name,
                "patent_count": len(patents),
                "patents": [{"id": p["id"], "title": p["title"]} for p in patents[:5]],
            }
            for name, patents in assignee_counts.items()
            if name != "Unknown"
        ],
        key=lambda x: x["patent_count"],
        reverse=True,
    )[:20]

    # Aggregate by year
    year_counts: dict[str, int] = {}
    for patent in all_patents:
        date = patent.get("date", "")
        year = date[:4] if date else "unknown"
        year_counts[year] = year_counts.get(year, 0) + 1

    filing_trends = sorted(
        [{"year": y, "count": c} for y, c in year_counts.items() if y != "unknown"],
        key=lambda x: x["year"],
    )

    # CPC distribution
    cpc_counts: dict[str, int] = {}
    for patent in all_patents:
        codes = patent.get("cpc_codes", "")
        if codes:
            for code in str(codes).split(";")[:3]:
                code = code.strip()[:4]
                if code:
                    cpc_counts[code] = cpc_counts.get(code, 0) + 1

    cpc_distribution = sorted(
        [{"cpc_code": c, "count": n} for c, n in cpc_counts.items()],
        key=lambda x: x["count"],
        reverse=True,
    )[:15]

    return {
        "technology": technology_description,
        "sources_searched": sources,
        "total_patents_found": len(all_patents),
        "top_assignees": top_assignees,
        "filing_trends": filing_trends,
        "cpc_distribution": cpc_distribution,
        "sample_patents": [
            {"id": p["id"], "title": p["title"], "assignee": p.get("assignee", ""), "date": p.get("date", "")}
            for p in all_patents[:10]
        ],
    }
