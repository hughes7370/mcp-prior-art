# mcp-prior-art

MCP server for AI-powered prior art search and patent landscape analysis. Search US and international patents alongside academic literature using natural language.

## What it does

- **Prior art search** — Describe an invention in plain English, get relevant patents and academic papers from multiple databases
- **Patent search** — Search USPTO and EPO with field filters (title, abstract, claims, assignee, CPC codes, dates)
- **Academic paper search** — Search 200M+ papers on Semantic Scholar (academic publications are valid prior art under 35 USC 102)
- **Landscape analysis** — Map a technology area: top patent holders, filing trends, CPC distribution

## Quick start

```bash
# Install
git clone https://github.com/hughes7370/mcp-prior-art.git
cd mcp-prior-art
pip install -e .

# Run
python -m mcp_prior_art.server
```

### Claude Desktop config

```json
{
  "mcpServers": {
    "prior-art": {
      "command": "python",
      "args": ["-m", "mcp_prior_art.server"],
      "cwd": "/path/to/mcp-prior-art"
    }
  }
}
```

## Tools

| Tool | Description |
|------|-------------|
| `search_prior_art_tool` | Multi-source prior art search from a natural language invention description |
| `search_patents` | Keyword patent search with field/assignee/CPC/date filters |
| `search_academic_papers` | Search Semantic Scholar for academic prior art |
| `analyze_patent_landscape` | Technology landscape: top assignees, filing trends, CPC distribution |
| `get_api_status` | Check which data sources are configured |

## Data sources

Works with **zero configuration** using free, no-auth APIs:

| Source | Auth | Coverage | Status |
|--------|------|----------|--------|
| USPTO PPUBS | None | US patents and applications | Always available |
| Semantic Scholar | None | 200M+ academic papers | Always available |
| EPO OPS | Free OAuth2 key | International patents (EP, WO, etc.) | Optional |
| USPTO ODP | Free API key | US patent metadata, families, prosecution | Optional |

### Adding optional API keys

Copy `.env.example` to `.env` and add keys for broader coverage:

```bash
cp .env.example .env
```

- **EPO OPS** — Register free at [developers.epo.org](https://developers.epo.org) for international patent search
- **USPTO ODP** — Register free at [data.uspto.gov](https://data.uspto.gov) for extended patent metadata
- **Semantic Scholar** — Request a key at [semanticscholar.org](https://www.semanticscholar.org/product/api) for higher rate limits

## Example usage

Ask Claude:

> "Search for prior art related to a system that uses LLM agents to automatically generate business strategy recommendations by analyzing market data from multiple sources"

> "Show me the patent landscape for multi-agent AI systems over the last 3 years"

> "Find academic papers about autonomous agent architectures with self-improvement capabilities"

## License

MIT
