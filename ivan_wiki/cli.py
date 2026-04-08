"""
ivan-wiki CLI
Knowledge base that compiles itself + grows with AutoResearch.
"""

import os
import sys
import click
from pathlib import Path
from datetime import datetime

from .ingest import ingest_source
from .query import query_wiki
from .lint import lint_wiki
from .status import wiki_status
from .init import init_wiki


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """ivan-wiki: Knowledge base that compiles itself.

    Combines Karpathy's LLM Wiki + AutoResearch.
    No database. No RAG. Just markdown + Claude.
    """
    pass


@cli.command()
@click.argument("name", default="my-wiki")
@click.option("--schema", default="b2b-decision",
              type=click.Choice(["b2b-decision", "research", "content-creator"]),
              help="Schema template to use")
def init(name, schema):
    """Initialize a new wiki.

    \b
    Examples:
      ivan-wiki init my-research
      ivan-wiki init company-kb --schema b2b-decision
    """
    init_wiki(name, schema)


@cli.command()
@click.argument("source")
@click.option("--no-research", is_flag=True, default=False,
              help="Skip AutoResearch (faster, no Tavily needed)")
@click.option("--wiki-dir", default=".", help="Path to wiki root directory")
def ingest(source, no_research, wiki_dir):
    """Ingest a source into the wiki.

    SOURCE can be a URL, file path, or text string.

    \b
    Examples:
      ivan-wiki ingest https://example.com/article
      ivan-wiki ingest ./notes/meeting.md
      ivan-wiki ingest "Anthropic ARR hit $14B in Feb 2026"
    """
    wiki_path = Path(wiki_dir).resolve()
    _check_wiki_exists(wiki_path)

    autoresearch = not no_research and bool(os.getenv("TAVILY_API_KEY"))

    if autoresearch:
        click.echo("🔍 AutoResearch enabled (Tavily)")
    else:
        click.echo("📥 Ingesting (no AutoResearch)")

    ingest_source(source, wiki_path, autoresearch=autoresearch)


@cli.command()
@click.argument("question")
@click.option("--wiki-dir", default=".", help="Path to wiki root directory")
@click.option("--file-back", is_flag=True, default=False,
              help="File the answer back into wiki if strong enough")
def query(question, wiki_dir, file_back):
    """Query the compiled wiki.

    \b
    Examples:
      ivan-wiki query "what are the key AI frameworks?"
      ivan-wiki query "how does Anthropic's growth work?" --file-back
    """
    wiki_path = Path(wiki_dir).resolve()
    _check_wiki_exists(wiki_path)

    query_wiki(question, wiki_path, file_back=file_back)


@cli.command()
@click.option("--wiki-dir", default=".", help="Path to wiki root directory")
@click.option("--fix", is_flag=True, default=False,
              help="Auto-fix orphaned pages and index gaps")
def lint(wiki_dir, fix):
    """Health check the wiki.

    Finds: contradictions, orphaned pages, stale content,
    missing concept pages, index gaps.

    \b
    Examples:
      ivan-wiki lint
      ivan-wiki lint --fix
    """
    wiki_path = Path(wiki_dir).resolve()
    _check_wiki_exists(wiki_path)

    lint_wiki(wiki_path, auto_fix=fix)


@cli.command()
@click.option("--wiki-dir", default=".", help="Path to wiki root directory")
def status(wiki_dir):
    """Show wiki stats and recent activity.

    \b
    Examples:
      ivan-wiki status
    """
    wiki_path = Path(wiki_dir).resolve()
    _check_wiki_exists(wiki_path)

    wiki_status(wiki_path)


def _check_wiki_exists(wiki_path: Path):
    """Verify this is a valid ivan-wiki directory."""
    if not (wiki_path / "wiki").exists():
        click.echo(
            f"❌ Not an ivan-wiki directory: {wiki_path}\n"
            "   Run 'ivan-wiki init' first.",
            err=True
        )
        sys.exit(1)


def main():
    cli()


if __name__ == "__main__":
    main()
