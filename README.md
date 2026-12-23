# Tool-Using Research Agent

A Python research agent that answers questions by choosing between two distinct tools (`web_search` and `fetch_page_excerpt`), enforces a hard step limit, keeps every claim traceable to a fetched source URL, and handles tool failures or empty results gracefully.

## How It Meets the Assessment Criteria
1. **At least two distinct tools**:
   - `web_search(query, max_results)` — searches the live web via `ddgs` and returns titles, URLs, and snippets.
   - `fetch_page_excerpt(url, max_chars)` — fetches and strips HTML from a specific HTTP/HTTPS URL so the agent can verify claims directly from source pages.
2. **Hard step limit**: `MAX_STEPS = 6` caps the loop in `run_research_agent()` so the agent can never loop indefinitely.
3. **Every claim traceable to a fetched source**: Every tool response returns structured source URLs, the system prompt enforces inline `[URL]` citations plus a final `Sources` list, and a session-level `fetched_urls` registry tracks every URL actually returned by tools.
4. **Graceful failure handling**: Both tools wrap network/parsing calls in `try/except`, validate inputs (e.g., URL scheme), and return structured error dicts (`{"ok": False, "error": ...}`) instead of crashing when a call fails or returns nothing.

## Setup
1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY` from Google AI Studio.

## Run
```bash
python agent.py
```
Enter a research question when prompted. The terminal prints the step count, tool calls made, cited answer, and the verified URLs retrieved during the session.
