"""ivan-wiki lint module — wiki health check"""

import re
from pathlib import Path


def lint_wiki(wiki_path: Path, auto_fix: bool = False):
    """Run health checks on the wiki."""
    wiki_dir = wiki_path / "wiki"
    issues = []

    pages = list(wiki_dir.rglob("*.md"))
    all_page_names = {p.stem for p in pages}
    page_contents = {p: p.read_text(encoding="utf-8") for p in pages}

    print(f"🔍 Checking {len(pages)} pages...\n")

    # 1. Conflicts flagged but unresolved
    conflicts = []
    for page, content in page_contents.items():
        if "⚠️ CONFLICT:" in content:
            conflicts.append(page.relative_to(wiki_path))
    if conflicts:
        print(f"⚠️  {len(conflicts)} page(s) with unresolved conflicts:")
        for p in conflicts:
            print(f"   → {p}")
        issues.append("conflicts")

    # 2. Orphaned pages (no [[links]] pointing to them)
    all_links = set()
    for content in page_contents.values():
        found = re.findall(r"\[\[([^\]]+)\]\]", content)
        all_links.update(f.lower().replace(" ", "-") for f in found)

    orphans = []
    for page in pages:
        if page.name in ("index.md", "log.md"):
            continue
        if page.stem.lower() not in all_links:
            orphans.append(page.relative_to(wiki_path))

    if orphans:
        print(f"\n🏝  {len(orphans)} orphaned page(s) (no links pointing to them):")
        for p in orphans[:10]:
            print(f"   → {p}")
        issues.append("orphans")

    # 3. Broken [[links]] (link target doesn't exist)
    broken = []
    for page, content in page_contents.items():
        found = re.findall(r"\[\[([^\]]+)\]\]", content)
        for link in found:
            link_name = link.lower().replace(" ", "-")
            if link_name not in {p.stem.lower() for p in pages}:
                broken.append((page.relative_to(wiki_path), link))

    if broken:
        print(f"\n🔗 {len(broken)} broken [[link]](s):")
        for page, link in broken[:10]:
            print(f"   → {page}: [[{link}]]")
        issues.append("broken_links")

    # 4. Pages not in index.md
    index_path = wiki_dir / "index.md"
    if index_path.exists():
        index_content = index_path.read_text(encoding="utf-8")
        not_indexed = []
        for page in pages:
            if page.name in ("index.md", "log.md"):
                continue
            if page.stem not in index_content and page.name not in index_content:
                not_indexed.append(page.relative_to(wiki_path))

        if not_indexed:
            print(f"\n📋 {len(not_indexed)} page(s) missing from index.md:")
            for p in not_indexed[:10]:
                print(f"   → {p}")
            issues.append("not_indexed")

    # 5. Summary
    if not issues:
        print("✅ Wiki is healthy! No issues found.")
    else:
        print(f"\n📊 Summary: {len(issues)} issue type(s) found")
        if auto_fix:
            print("🔧 Auto-fix not yet implemented for all issue types.")
