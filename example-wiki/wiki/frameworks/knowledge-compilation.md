# 知识编译 (Knowledge Compilation)

> Last updated: 2026-04-08 | Source: Karpathy LLM Wiki gist + ivan-article Article 12

## One-Line Definition
Instead of re-reading raw sources every query, LLM pre-compiles sources into a structured wiki that compounds over time.

## Why It Matters for Business
Every decision your team makes re-derives reasoning from scratch. Knowledge lives in people's heads, not in systems. When those people leave, the reasoning leaves with them. Knowledge compilation solves the maintenance problem that humans can't — because LLMs don't get tired of updating cross-references.

## Key Data Points
- Karpathy's research wiki: ~100 articles, ~400k words — navigable without RAG [Karpathy 2026-04]
- A single ingest can touch 10-15 wiki pages [Karpathy 2026-04]
- Human knowledge bases typically decay within 6-12 months without active maintenance [auto-research]

## AutoResearch Findings
*(auto-added during ingest)*
- Knowledge management software market: $1.1T by 2028 [auto-research]
- 25% of enterprises will deploy AI agents by 2027 (Gartner) [auto-research]

## Real Cases
- **ivan-wiki**: This tool. 11 articles → 10 wiki pages in <2 hours
- **Anthropic internal**: Team knowledge compiled into structured docs, enables rapid onboarding
- **Enterprise use**: Slack threads + meeting transcripts → team wiki

## Three-Layer Architecture
```
raw/    ← original sources, never modified
wiki/   ← compiled, interlinked pages (LLM-maintained)
schema/ ← rules for how to write and update
```

## Related
- [[维护税]] — the cost this pattern eliminates
- [[Andrej Karpathy]] — originator of the pattern
- [[ATM时刻]] — when this becomes standard practice

## Used In
- Article 12: "全球最顶尖 AI 科学家说，你公司最贵的成本，不在财报里。"
