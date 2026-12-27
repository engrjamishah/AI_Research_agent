"""A free web search tool (DuckDuckGo) that the CrewAI agent can use."""

from typing import Callable

from crewai.tools import BaseTool
from ddgs import DDGS
from pydantic import BaseModel, Field, PrivateAttr


class SearchInput(BaseModel):
    query: str = Field(..., description="Short web search query, 3 to 8 words.")


def duckduckgo(query: str, max_results: int = 5) -> list[dict]:
    """Search DuckDuckGo. If it is blocked or empty, let ddgs try other free engines."""
    for backend in ("duckduckgo", "auto"):
        try:
            results = DDGS(timeout=15).text(query, max_results=max_results, backend=backend)
            if results:
                return results
        except Exception:
            continue  # try the next option
    return []


class WebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = (
        "Search the web. Returns numbered results with title, link and summary. "
        "Cite a result in the report with its number, for example [2]."
    )
    args_schema: type[BaseModel] = SearchInput

    max_searches: int = 5
    _on_search: Callable[[str], None] = PrivateAttr()
    _sources: list = PrivateAttr(default_factory=list)
    _count: int = PrivateAttr(default=0)

    def __init__(self, on_search: Callable[[str], None], **kwargs):
        super().__init__(**kwargs)
        self._on_search = on_search

    @property
    def sources(self) -> list[dict]:
        return self._sources

    @property
    def count(self) -> int:
        return self._count

    def _run(self, query: str) -> str:
        if self._count >= self.max_searches:
            return "Search limit reached. Write the final report now using the results you have."
        self._count += 1
        self._on_search(f"🔎 Searching: {query}")

        lines = []
        for item in duckduckgo(query):
            url = item.get("href", "")
            if not url.startswith("http"):
                continue
            # Give every unique link one permanent number
            number = next((i for i, s in enumerate(self._sources, 1) if s["url"] == url), None)
            if number is None:
                title = item.get("title", "Untitled").replace("[", "(").replace("]", ")")
                self._sources.append({"title": title, "url": url})
                number = len(self._sources)
            lines.append(f"[{number}] {item.get('title', '')}\n{url}\n{item.get('body', '')}")

        return "\n\n".join(lines) or "No results. Try a different, simpler query."
