# ivan-wiki 🌱

> Karpathy 的 LLM Wiki + AutoResearch，合二为一。
> 会自己编译、自己生长的知识库。

**无数据库。无 RAG。无 Docker。只需 markdown + Claude。**

[ivan-*](https://github.com/vanyiliu) 系列工具之一，by [@vanyiliu](https://x.com/vanyiliu)

---

## 问题

每次你向 LLM 提问，它都在从头理解一遍世界。知识没有积累，只是被反复检索。

Karpathy 在 2026 年 4 月说：
> *"模型每次回答问题，都在重新发现知识。没有积累。"*

**ivan-wiki 用两个想法解决这件事：**

1. **LLM Wiki**（Karpathy，2026-04）：构建持久的、编译好的 markdown wiki，而非原始检索
2. **AutoResearch**（Karpathy，2026-03）：新内容进来时，自动搜索关联事实后再归档

结果：一个不只是存储、而是持续复利的知识库。

---

## 演示

```bash
pip install ivan-wiki

ivan-wiki init my-kb
cd my-kb

# 摄入任何内容
ivan-wiki ingest https://example.com/article
# → 读取内容
# → 自动搜索 3 个关联话题（Tavily）
# → 创建/更新 wiki 页面
# → 展示变更 diff

ivan-wiki query "核心框架有哪些？"
# → 从编译好的 wiki 回答，带引用来源

ivan-wiki lint
# → 发现矛盾、孤立页面、知识空白
```

---

## 工作原理

```
输入（URL / 文件 / 笔记）
    ↓
[ INGEST 摄入 ]
    ↓ 读取内容
    ↓ 提取关键实体
    ↓
[ AUTORESEARCH 自动研究 ]  ← Karpathy AutoResearch 理念
    ↓ 用 Tavily 搜索关联事实（可选）
    ↓ 找到支持证据 + 矛盾点
    ↓
[ COMPILE 编译 ]
    ↓ 更新 wiki 页面
    ↓ 建立双向链接
    ↓ 写入 log.md
    ↓
[ wiki/ ]  ← 你的编译好的、自链接的知识库
    ↓
[ QUERY 查询 ]  → 带引用回答，不再重读原始资料
```

---

## 安装

```bash
pip install ivan-wiki

export ANTHROPIC_API_KEY=你的key
export TAVILY_API_KEY=你的key   # 可选，启用 AutoResearch
```

---

## 内置 Schema 模板

**`b2b-decision`**（默认）— B2B 商业决策知识库
- 框架、公司案例、市场概念、决策日志
- 经过实战验证：驱动 Ivan 的 AI 商业内容生产 3 个月

**`research`** — 研究与学习
- 论文、实验、假设、未解决问题

**`content-creator`** — 内容生产
- 选题、来源、角度、已发布内容

---

## ivan-* 系列

| 工具 | 功能 |
|------|------|
| [ivan-article](https://github.com/vanyiliu/ivan-article) | 公众号文章生产 pipeline |
| [ivan-consult](https://github.com/vanyiliu/ivan-consult) | AI 企业决策诊断 |
| **ivan-wiki** | 自编译、自生长的知识库 |

每个工具都是在真实业务场景中构建，不是概念验证。

---

## License

MIT
