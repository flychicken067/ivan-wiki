"""ivan-wiki init module"""

from pathlib import Path
import shutil

SCHEMAS_DIR = Path(__file__).parent.parent / "schemas"

INDEX_TEMPLATE = """# Wiki Index

> Auto-maintained by ivan-wiki. Do not edit manually.

## Frameworks
*(none yet)*

## Companies
*(none yet)*

## Concepts
*(none yet)*

## People
*(none yet)*

## Events
*(none yet)*
"""

LOG_TEMPLATE = """# Activity Log

*(entries appended automatically by ivan-wiki)*

"""


def init_wiki(name: str, schema: str = "b2b-decision"):
    """Initialize a new wiki directory."""
    wiki_root = Path(name)

    if wiki_root.exists():
        print(f"❌ Directory '{name}' already exists.")
        return

    # Create structure
    dirs = [
        wiki_root / "raw",
        wiki_root / "wiki" / "frameworks",
        wiki_root / "wiki" / "companies",
        wiki_root / "wiki" / "concepts",
        wiki_root / "wiki" / "people",
        wiki_root / "wiki" / "events",
        wiki_root / "schema",
    ]
    for d in dirs:
        d.mkdir(parents=True)

    # Write index and log
    (wiki_root / "wiki" / "index.md").write_text(INDEX_TEMPLATE, encoding="utf-8")
    (wiki_root / "wiki" / "log.md").write_text(LOG_TEMPLATE, encoding="utf-8")

    # Copy schema
    schema_src = SCHEMAS_DIR / f"{schema}.md"
    schema_dst = wiki_root / "schema" / "rules.md"
    if schema_src.exists():
        shutil.copy(schema_src, schema_dst)
    else:
        schema_dst.write_text(f"# Schema: {schema}\n\nAdd your wiki rules here.\n", encoding="utf-8")

    # Write .env hint
    (wiki_root / ".env.example").write_text(
        "ANTHROPIC_API_KEY=your_key_here\nTAVILY_API_KEY=your_key_here  # optional\n",
        encoding="utf-8"
    )

    print(f"""
✅ Created wiki: {name}/

Structure:
  {name}/
  ├── raw/          ← drop your sources here
  ├── wiki/         ← compiled knowledge (auto-maintained)
  │   ├── index.md
  │   ├── log.md
  │   ├── frameworks/
  │   ├── companies/
  │   ├── concepts/
  │   └── people/
  └── schema/
      └── rules.md  ← schema: {schema}

Next steps:
  cd {name}
  ivan-wiki ingest https://example.com/article
  ivan-wiki query "what did I learn today?"
""")
