from dataclasses import dataclass, field
import html
import os
import re
from pathlib import Path
from urllib.parse import urlparse

import requests
from ddgs import DDGS
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)

MAX_STEPS = 6


@dataclass
class ResearchSession:
    """Per-run state for URLs discovered and verified during a single agent execution."""

    searched_urls: set[str] = field(default_factory=set)
    fetched_urls: set[str] = field(default_factory=set)

    def web_search(self, query: str, max_results: int = 5) -> dict:
        """Search the web for general pages and return titles, URLs, and snippets."""
        try:
            results = list(DDGS().text(query, max_results=max_results) or [])
        except Exception as exc:
            return {"ok": False, "error": f"web_search failed: {exc}", "results": []}

        cleaned = []
        for item in results:
            url = (item.get("href") or "").strip()
            if not url:
                continue
            self.searched_urls.add(url)
            cleaned.append(
                {
                    "title": (item.get("title") or "").strip(),
                    "url": url,
                    "snippet": (item.get("body") or "").strip(),
                }
            )

        if not cleaned:
            return {"ok": False, "error": "No web results returned.", "results": []}
        return {"ok": True, "results": cleaned}

    def fetch_page_excerpt(self, url: str, max_chars: int = 2000) -> dict:
        """Fetch a plain-text excerpt from a specific HTTP/HTTPS URL for verification."""
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return {
                "ok": False,
                "error": "Invalid URL scheme (must be http/https).",
                "url": url,
                "excerpt": "",
            }

        try:
            resp = requests.get(
                url,
                timeout=10,
                headers={"User-Agent": "ResearchAgent/1.0"},
            )
            resp.raise_for_status()
        except Exception as exc:
            return {"ok": False, "error": f"Fetch failed: {exc}", "url": url, "excerpt": ""}

        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", resp.text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            return {"ok": False, "error": "Page contained no readable text.", "url": url, "excerpt": ""}

        self.fetched_urls.add(url)
        return {"ok": True, "url": url, "excerpt": text[:max_chars]}


def run_research_agent(question: str, max_steps: int = MAX_STEPS) -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env")

    session = ResearchSession()
    model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    client = genai.Client(api_key=api_key)
    chat = client.chats.create(
        model=model_name,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are a grounded research agent with two tools: web_search and fetch_page_excerpt. "
                "Every factual claim MUST be traceable to a URL returned by a tool in this session. "
                "Cite sources inline as [URL] and include a final 'Sources' section listing every cited URL. "
                "If a tool fails or returns nothing, state clearly what could not be verified instead of guessing."
            ),
            tools=[session.web_search, session.fetch_page_excerpt],
            temperature=0.2,
        ),
    )

    steps = 0
    message = question
    collected_texts: list[str] = []

    while steps < max_steps:
        steps += 1
        print(f"[Step {steps}/{max_steps}]")
        try:
            response = chat.send_message(message)
        except Exception as exc:
            collected_texts.append(f"[Step {steps} error: {exc}]")
            break

        if response.text:
            collected_texts.append(response.text)

        fn_calls = response.function_calls or []
        if not fn_calls:
            break

        if steps == max_steps:
            try:
                final_resp = chat.send_message(
                    "Step limit reached. Provide your best grounded answer now using only "
                    "sources already retrieved, and explicitly note any unverified claims."
                )
                if final_resp.text:
                    collected_texts.append(final_resp.text)
            except Exception as exc:
                collected_texts.append(f"[Finalization error: {exc}]")
            break

        message = "Continue if needed, or provide the final cited answer."

    answer = "\n\n".join(collected_texts) if collected_texts else "No answer could be generated."

    if session.fetched_urls:
        fetched_list = "\n".join(f"- {u}" for u in sorted(session.fetched_urls))
        answer += f"\n\n---\nVerified URLs fetched in this session ({len(session.fetched_urls)}):\n{fetched_list}"
    else:
        answer += "\n\n---\nNote: No URLs were successfully fetched during this session."

    if session.searched_urls:
        searched_list = "\n".join(f"- {u}" for u in sorted(session.searched_urls))
        answer += f"\n\nSearch result URLs discovered ({len(session.searched_urls)}):\n{searched_list}"

    return answer


if __name__ == "__main__":
    q = input("Research question: ").strip()
    if q:
        print("\n" + run_research_agent(q))
