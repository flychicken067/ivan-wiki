"""
ivan-wiki ingest module
Core pipeline: Read → AutoResearch → Compile → Log
"""

import os
import re
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional
import anthropic


def ingest_source(source: str, wiki_path: Path, autoresearch: bool = True):
    """
    Main ingest pipeline.
    1. Read source content
    2. AutoResearch (if enabled)
    3. Compile into wiki
    4. Log activity
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    # Step 1: Read source
    print(f"📖 Reading: {source}")
    content = _read_source(source)
    if not content:
        print("❌ Could not read source.")
        return

    # Step 2: AutoResearch
    research_findings = []
    if autoresearch:
        entities = _extract_entities(client, content)
        print(f"🔍 AutoResearch: searching {len(entities)} entities...")
        research_findings = _run_autoresearch(entities)

    # Step 3: Load existing wiki context
    wiki_dir = wiki_path / "wiki"
    index_content = _read_file(wiki_dir / "index.md")
    schema_content = _read_file(wiki_path / "schema" / "rules.md")

    # Step 4: Compile via Claude
    print("🧠 Compiling into wiki...")
    pages_to_update = _compile_with_claude(
        client=client,
        source=source,
        content=content,
        research_findings=research_findings,
        wiki_path=wiki_path,
        index_content=index_content,
        schema_content=schema_content,
    )

    # Step 5: Write pages
    written = []
    for page_path, page_content in pages_to_update.items():
        full_path = wiki_path / page_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(page_content, encoding="utf-8")
        written.append(page_path)
        print(f"  ✓ {page_path}")

    # Step 6: Log activity
    _append_log(
        wiki_path=wiki_path,
        action="ingest",
        source=source,
        research_queries=[e for e in (entities if autoresearch else [])],
        pages_affected=written,
    )

    print(f"\n✅ Done. {len(written)} pages updated.")


def _read_source(source: str) -> Optional[str]:
    """Read from URL, file, or treat as raw text."""
    # File
    if Path(source).exists():
        return Path(source).read_text(encoding="utf-8")

    # URL — use requests if available, else hint
    if source.startswith(("http://", "https://")):
        try:
            import requests
            resp = requests.get(source, timeout=15)
            resp.raise_for_status()
            # Strip HTML if needed
            text = resp.text
            if "<html" in text.lower():
                # Basic HTML stripping
                text = re.sub(r"<[^>]+>", " ", text)
                text = re.sub(r"\s+", " ", text).strip()
            return text[:50000]  # cap at 50k chars
        except ImportError:
            print("⚠️  Install 'requests' for URL fetching: pip install requests")
            return None
        except Exception as e:
            print(f"⚠️  Could not fetch URL: {e}")
            return None

    # Raw text
    return source


def _extract_entities(client: anthropic.Anthropic, content: str) -> list[str]:
    """Extract 3 key entities/claims for AutoResearch."""
    resp = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=256,
        messages=[{
            "role": "user",
            "content": f"""Extract the 3 most important entities or claims from this content that would benefit from additional research. Return ONLY a JSON array of 3 strings, nothing else.

Content:
{content[:3000]}

Example output: ["Anthropic ARR growth", "LLM knowledge base pattern", "Karpathy AutoResearch"]"""
        }]
    )
    try:
        import json
        text = resp.content[0].text.strip()
        return json.loads(text)
    except Exception:
        return []


def _run_autoresearch(entities: list[str]) -> list[dict]:
    """Search for related facts using Tavily."""
    try:
        from tavily import TavilyClient
        tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    except ImportError:
        print("⚠️  Install 'tavily-python' for AutoResearch: pip install tavily-python")
        return []

    findings = []
    for entity in entities:
        try:
            results = tavily.search(entity, max_results=3)
            findings.append({
                "query": entity,
                "results": [
                    {"title": r.get("title", ""), "content": r.get("content", "")[:500]}
                    for r in results.get("results", [])
                ]
            })
            print(f"  → {entity}: {len(results.get('results', []))} results")
        except Exception as e:
            print(f"  ⚠️  AutoResearch failed for '{entity}': {e}")

    return findings


def _compile_with_claude(
    client: anthropic.Anthropic,
    source: str,
    content: str,
    research_findings: list,
    wiki_path: Path,
    index_content: str,
    schema_content: str,
) -> dict[str, str]:
    """
    Ask Claude to compile content into wiki pages.
    Returns {relative_path: page_content} for all pages to write.
    """
    # Read existing relevant pages for context
    existing_pages = _sample_existing_pages(wiki_path)

    research_text = ""
    if research_findings:
        research_text = "\n\nAUTORESEARCH FINDINGS:\n"
        for f in research_findings:
            research_text += f"\nQuery: {f['query']}\n"
            for r in f["results"]:
                research_text += f"- {r['title']}: {r['content'][:200]}\n"

    prompt = f"""You are maintaining a personal knowledge wiki. A new source has been ingested.

WIKI SCHEMA RULES:
{schema_content or "Use standard markdown with [[links]] between pages."}

CURRENT WIKI INDEX:
{index_content or "(empty wiki)"}

EXISTING PAGES SAMPLE:
{existing_pages}

NEW SOURCE: {source}

SOURCE CONTENT:
{content[:8000]}
{research_text}

Your task:
1. Determine which wiki pages need to be created or updated
2. Write the full content for each page
3. Use [[Page Name]] syntax for cross-references
4. Mark AutoResearch facts with [auto-research] citation
5. Mark contradictions with ⚠️ CONFLICT: prefix
6. Always update wiki/index.md

Return a JSON object where keys are relative file paths (e.g. "wiki/frameworks/maintenance-tax.md") and values are the complete file content.

Return ONLY valid JSON, no other text. Example:
{{
  "wiki/frameworks/example.md": "# Example\\n\\nContent here...",
  "wiki/index.md": "# Index\\n\\n## Frameworks\\n- [[Example]]..."
}}"""

    resp = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}]
    )

    try:
        import json
        text = resp.content[0].text.strip()
        # Extract JSON if wrapped in markdown code block
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        return json.loads(text)
    except Exception as e:
        print(f"⚠️  Could not parse Claude response: {e}")
        return {}


def _sample_existing_pages(wiki_path: Path) -> str:
    """Read a sample of existing wiki pages for context."""
    wiki_dir = wiki_path / "wiki"
    pages = list(wiki_dir.rglob("*.md"))[:5]  # sample max 5 pages
    if not pages:
        return "(no existing pages)"

    result = []
    for p in pages:
        content = p.read_text(encoding="utf-8")[:500]
        rel = p.relative_to(wiki_path)
        result.append(f"--- {rel} ---\n{content}\n")
    return "\n".join(result)


def _read_file(path: Path) -> str:
    """Read a file, return empty string if not exists."""
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def _append_log(
    wiki_path: Path,
    action: str,
    source: str,
    research_queries: list,
    pages_affected: list,
):
    """Append an entry to wiki/log.md."""
    log_path = wiki_path / "wiki" / "log.md"
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    entry = f"""
## {timestamp}
**Action**: {action}
**Source**: {source}
**AutoResearch queries**: {", ".join(research_queries) if research_queries else "none"}
**Pages affected**: {", ".join(pages_affected) if pages_affected else "none"}

---
"""
    if log_path.exists():
        existing = log_path.read_text(encoding="utf-8")
        # Insert after header
        if "# Activity Log" in existing:
            new_content = existing.replace("# Activity Log\n", f"# Activity Log\n{entry}")
        else:
            new_content = existing + entry
    else:
        new_content = f"# Activity Log\n{entry}"

    log_path.write_text(new_content, encoding="utf-8")
