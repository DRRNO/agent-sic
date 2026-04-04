#!/usr/bin/env python3
"""
arXiv MCP server for agent-sci literature module.

Provides two tools:
  - arxiv_search: search papers by keyword
  - arxiv_get_paper: get metadata for a specific paper by arXiv ID

Setup:
  pip install mcp arxiv
  Configure in Claude Code settings.json (see docs/getting-started.md)
"""

from datetime import datetime

import arxiv
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("arxiv-agent-sci")


def _first_author_surname(paper: arxiv.Result) -> str:
    if not paper.authors:
        return "unknown"
    full_name = paper.authors[0].name
    return full_name.strip().split()[-1]


def _guess_venue(paper: arxiv.Result) -> str:
    if paper.journal_ref:
        return paper.journal_ref[:60].strip()
    # Use primary category as fallback
    if paper.primary_category:
        return f"arXiv:{paper.primary_category}"
    return "arXiv"


def _suggest_id(surname: str, year: int, arxiv_id: str) -> str:
    # Remove dots from arXiv ID (e.g. "2005.11401" -> "200511401")
    short = arxiv_id.replace(".", "").replace("/", "")
    return f"{surname.lower()}{year}_{short}"


@mcp.tool()
def arxiv_search(query: str, max_results: int = 5) -> str:
    """
    Search arXiv papers by keyword, author, or topic.

    Returns a numbered list with metadata ready for agent-sci index.yaml.

    Args:
        query: Search terms (e.g. "RAG retrieval augmented generation", "Hinton 2006")
        max_results: How many results to return (1-20, default 5)
    """
    max_results = max(1, min(int(max_results), 20))

    client = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )

    papers = list(client.results(search))
    if not papers:
        return f'未找到与"{query}"相关的论文，请尝试换个关键词。'

    lines = [f'arXiv 搜索结果："{query}"（共 {len(papers)} 篇）\n']
    for i, paper in enumerate(papers, 1):
        surname = _first_author_surname(paper)
        year = paper.published.year
        arxiv_id = paper.get_short_id()
        venue = _guess_venue(paper)
        suggested_id = _suggest_id(surname, year, arxiv_id)
        abstract = paper.summary.replace("\n", " ")[:200]

        lines.append(
            f"{i}. **{paper.title}**\n"
            f"   arXiv ID: `{arxiv_id}` | 建议 index ID: `{suggested_id}`\n"
            f"   {surname} et al. | {year} | {venue}\n"
            f"   摘要: {abstract}...\n"
            f"   PDF: {paper.pdf_url}\n"
        )

    lines.append(
        "提示：说「第 N 篇加入待读列表」，我会自动生成 index.yaml 条目。"
    )
    return "\n".join(lines)


@mcp.tool()
def arxiv_get_paper(arxiv_id: str) -> str:
    """
    Get full metadata for a specific arXiv paper and generate an index.yaml entry.

    The returned YAML entry can be directly appended to workspace/literature/index.yaml.
    Fields 'type', 'keywords', and 'relevance' need manual confirmation.

    Args:
        arxiv_id: arXiv paper ID, e.g. "2005.11401" or "cs/0501066"
    """
    client = arxiv.Client()
    search = arxiv.Search(id_list=[arxiv_id.strip()])

    try:
        paper = next(client.results(search))
    except StopIteration:
        return (
            f"未找到论文 `{arxiv_id}`，请检查 ID 格式。\n"
            "正确格式示例：2005.11401 或 cs/0501066"
        )

    surname = _first_author_surname(paper)
    year = paper.published.year
    venue = _guess_venue(paper)
    suggested_id = _suggest_id(surname, year, paper.get_short_id())
    today = datetime.now().strftime("%Y-%m-%d")
    abstract_short = paper.summary.replace("\n", " ")[:150]

    entry = (
        f"论文元数据已获取：\n\n"
        f"**{paper.title}**\n"
        f"arXiv: {paper.get_short_id()} | PDF: {paper.pdf_url}\n\n"
        f"以下为生成的 index.yaml 条目（`type`、`keywords`、`relevance` 需确认）：\n\n"
        f"```yaml\n"
        f"  - id: {suggested_id}\n"
        f"    title: \"{paper.title}\"\n"
        f"    first_author: \"{surname}\"\n"
        f"    year: {year}\n"
        f"    venue: {venue}\n"
        f"    type: method          # 请确认：method / survey / system / workshop\n"
        f"    keywords: []          # 请手动填写 3-6 个关键词\n"
        f"    status: to_read\n"
        f"    note_file: \"\"\n"
        f"    relevance: 3          # 请确认：1-5\n"
        f"    summary: \"{abstract_short}...\"\n"
        f"    added_date: {today}\n"
        f"    related_experiments: []\n"
        f"    priority: medium\n"
        f"    source: \"arXiv 搜索\"\n"
        f"```\n"
    )
    return entry


if __name__ == "__main__":
    mcp.run(transport="stdio")
