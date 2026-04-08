"""ivan-wiki status module"""

import re
from pathlib import Path
from collections import Counter


def wiki_status(wiki_path: Path):
    """Show wiki statistics and recent activity."""
    wiki_dir = wiki_path / "wiki"
    pages = list(wiki_dir.rglob("*.md"))

    print(f"\n📊 Wiki Status: {wiki_path.name}\n")
    print(f"  Total pages: {len(pages)}")

    # Count by category
    cats = Counter(p.parent.name for p in pages if p.parent != wiki_dir)
    for cat, count in cats.most_common():
        print(f"  {cat}: {count} pages")

    # Most-linked pages
    all_links = []
    for page in pages:
        content = page.read_text(encoding="utf-8")
        all_links.extend(re.findall(r"\[\[([^\]]+)\]\]", content))

    if all_links:
        print(f"\n🔗 Most referenced:")
        for name, count in Counter(all_links).most_common(5):
            print(f"  [[{name}]]: {count} links")

    # Open conflicts
    conflicts = sum(
        1 for p in pages
        if "⚠️ CONFLICT:" in p.read_text(encoding="utf-8")
    )
    if conflicts:
        print(f"\n⚠️  Open conflicts: {conflicts} page(s)")

    # Recent log entries
    log_path = wiki_dir / "log.md"
    if log_path.exists():
        log = log_path.read_text(encoding="utf-8")
        entries = [l for l in log.split("\n## ") if l.startswith("20")]
        recent = entries[:5]
        if recent:
            print(f"\n📋 Recent activity ({len(entries)} total):")
            for e in recent:
                first_line = e.split("\n")[0]
                print(f"  {first_line}")

    print()
