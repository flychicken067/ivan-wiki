# ivan-wiki 🌱

> Karpathy's LLM Wiki + AutoResearch, combined into one tool.
> Your knowledge base that compiles itself — and grows itself.

**No database. No RAG. No Docker. Just markdown + Claude.**

> Not Grokipedia. Your knowledge, your files, your judgment.
> AI does the maintenance. You do the thinking.

Part of the [ivan-*](https://github.com/vanyiliu) series by [@vanyiliu](https://x.com/vanyiliu)

---

## The Problem

Every time you need to answer a question, your LLM re-reads everything from scratch.  
Knowledge isn't accumulated. It's just repeatedly retrieved.

Karpathy called this out in April 2026:
> *"The LLM is rediscovering knowledge from scratch on every question. There's no accumulation."*

**ivan-wiki fixes this with two ideas combined:**

1. **LLM Wiki** (Karpathy, Apr 2026): Build a persistent, compiled markdown wiki instead of raw retrieval
2. **AutoResearch** (Karpathy, Mar 2026): When new content arrives, automatically research related facts before filing

The result: a knowledge base that doesn't just store — it compounds.

---

## Demo

```bash
pip install ivan-wiki

ivan-wiki init my-kb
cd my-kb

# Ingest anything
ivan-wiki ingest https://example.com/article
# → reads content
# → auto-searches 3 related topics (Tavily)
# → creates/updates wiki pages
# → shows diff of what changed

ivan-wiki query "what are the key frameworks?"
# → answers from compiled wiki with citations

ivan-wiki lint
# → finds contradictions, orphaned pages, knowledge gaps
```

---

## How It Works

```
Input (URL / file / note)
    ↓
[ INGEST ]
    ↓ reads content
    ↓ extracts key entities
    ↓
[ AUTORESEARCH ]  ← Karpathy's AutoResearch idea
    ↓ searches Tavily for related facts (optional)
    ↓ finds supporting evidence + contradictions
    ↓
[ COMPILE ]
    ↓ updates wiki pages
    ↓ builds cross-references
    ↓ appends to log.md
    ↓
[ wiki/ ]  ← your compiled, self-linking knowledge base
    ↓
[ QUERY ]  → answers with citations, no re-reading raw sources
```

**Division of labor:**
- You curate sources, ask questions, make decisions
- ivan-wiki handles summarization, filing, maintenance, research

---

## Structure

```
my-kb/
├── raw/          # your sources (unchanged)
│   ├── articles/
│   ├── notes/
│   └── transcripts/
├── wiki/         # compiled knowledge (LLM-maintained)
│   ├── index.md        # master catalog
│   ├── log.md          # activity log
│   ├── frameworks/     # mental models & frameworks
│   ├── companies/      # company profiles
│   ├── concepts/       # core concepts
│   └── people/         # key people
└── schema/
    └── rules.md        # how to write, update, maintain
```

---

## Installation

```bash
pip install ivan-wiki
```

**Requirements:**
- Python 3.10+
- Claude API key (`ANTHROPIC_API_KEY`)
- Tavily API key (`TAVILY_API_KEY`) — optional, enables AutoResearch

```bash
export ANTHROPIC_API_KEY=your_key
export TAVILY_API_KEY=your_key   # optional
```

---

## Commands

| Command | Description |
|---------|-------------|
| `ivan-wiki init [name]` | Initialize a new wiki |
| `ivan-wiki ingest [source]` | Ingest URL, file, or text. Triggers AutoResearch. |
| `ivan-wiki query [question]` | Query compiled wiki, get cited answers |
| `ivan-wiki lint` | Health check: gaps, contradictions, orphaned pages |
| `ivan-wiki status` | Show wiki stats and recent activity |

---

## Schemas (Pre-built Templates)

ivan-wiki ships with three opinionated schemas:

**`b2b-decision`** — For business decision knowledge (default)
- Frameworks, company cases, market concepts, decision logs
- Battle-tested: powers Ivan's AI business content for 3 months

**`research`** — For research & learning
- Papers, experiments, hypotheses, open questions

**`content-creator`** — For content production
- Topics, sources, angles, published pieces

```bash
ivan-wiki init my-kb --schema b2b-decision
```

---

## Claude Code Skill

ivan-wiki also ships as a Claude Code skill for use inside Claude Code:

```bash
# In Claude Code
/ivan-wiki ingest https://example.com
/ivan-wiki query "what changed in AI this week?"
```

See [SKILL.md](SKILL.md) for full skill documentation.

---

## The ivan-* Series

ivan-wiki is part of a series of AI-native tools built while running a real AI business:

| Tool | What it does |
|------|-------------|
| [ivan-article](https://github.com/vanyiliu/ivan-article) | WeChat article production pipeline |
| [ivan-consult](https://github.com/vanyiliu/ivan-consult) | AI business decision diagnosis |
| **ivan-wiki** | Knowledge base that compiles + grows itself |

Each tool is built from real use, not speculation.

---

## Why This vs. Other Implementations

| | ivan-wiki | lucasastorian/llmwiki | nash_su/autocli |
|--|-----------|----------------------|-----------------|
| Setup | `pip install` | Supabase + S3 + Docker | CLI + Chrome ext |
| AutoResearch | ✅ built-in | ❌ | ✅ (web focus) |
| Schemas | ✅ 3 templates | ❌ | ❌ |
| Database | ❌ none needed | Postgres + S3 | — |
| Claude Code skill | ✅ | ❌ | ❌ |
| Chinese docs | ✅ | ❌ | ✅ |

---

## Roadmap

- [ ] MCP server mode (connect any tool to your wiki)
- [ ] Git-based wiki sync (team wikis)
- [ ] Watch mode (auto-ingest new files in raw/)
- [ ] Export to Obsidian vault

---

## Credits

Inspired by:
- [Andrej Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) (Apr 2026)
- [Andrej Karpathy's AutoResearch](https://github.com/karpathy/autoresearch) (Mar 2026)
- [nash_su's autocli](https://x.com/nash_su) — DeepResearch for B2B delivery

Built by [Ivan Lau / 一万刘](https://x.com/vanyiliu)

---

## License

MIT
