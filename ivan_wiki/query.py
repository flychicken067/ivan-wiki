"""ivan-wiki query module"""

import os
from pathlib import Path
import anthropic


def query_wiki(question: str, wiki_path: Path, file_back: bool = False):
    """Query the compiled wiki and return a cited answer."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    wiki_dir = wiki_path / "wiki"

    # Read index to find relevant pages
    index = (wiki_dir / "index.md").read_text(encoding="utf-8") if (wiki_dir / "index.md").exists() else ""

    # Read all wiki pages (at this scale, fits in context)
    pages_content = []
    for page in wiki_dir.rglob("*.md"):
        if page.name in ("log.md",):
            continue
        rel = page.relative_to(wiki_path)
        content = page.read_text(encoding="utf-8")
        pages_content.append(f"=== {rel} ===\n{content}\n")

    all_wiki = "\n".join(pages_content)

    prompt = f"""You are answering a question using a compiled knowledge wiki.
Answer ONLY from the wiki content. Cite sources with [page-name] inline.
If the wiki doesn't contain enough information, say so clearly.

WIKI CONTENT:
{all_wiki[:30000]}

QUESTION: {question}

Provide a clear, direct answer with citations."""

    print(f"\n🔎 Querying wiki for: {question}\n")

    resp = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    answer = resp.content[0].text
    print(answer)

    if file_back:
        _offer_to_file_back(client, question, answer, wiki_path)


def _offer_to_file_back(client, question: str, answer: str, wiki_path: Path):
    """Offer to file the Q&A back into the wiki."""
    print("\n💾 File this answer back into the wiki? [y/N] ", end="")
    if input().strip().lower() == "y":
        # Create a query-results page
        safe_name = question[:40].lower().replace(" ", "-").replace("?", "")
        page_path = wiki_path / "wiki" / "queries" / f"{safe_name}.md"
        page_path.parent.mkdir(parents=True, exist_ok=True)
        page_path.write_text(
            f"# Q: {question}\n\n{answer}\n\n*Filed from query on {__import__('datetime').date.today()}*\n",
            encoding="utf-8"
        )
        print(f"  ✓ Filed to {page_path.relative_to(wiki_path)}")
