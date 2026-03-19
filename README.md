# Nexus Research

> An AI research agent that reads the internet for you — and interviews you before it starts.

Most research tools take your query and summarize search snippets. Nexus Research actually reads full pages, builds a semantic knowledge base, and writes a structured report grounded entirely in real sources.

## How It Works

```
You type a topic
      ↓
Agent asks you 1-3 clarifying questions
      ↓
Crafts a precise search query based on your answers
      ↓
Visits 5 full pages — reads complete content
      ↓
Saves everything into ChromaDB vector database
      ↓
Searches the database 3x from different angles
      ↓
Writes a full structured research report
      ↓
Saves it as a .md file with cited sources
```

## Sample Output

Every report follows this structure:

1. **Executive Summary** — high level overview
2. **Core Concepts & Definitions** — deep dive
3. **Key Findings & Detailed Analysis** — the bulk, with cited sources
4. **Conclusion & Future Outlook**
5. **References** — every URL the agent actually visited

Every claim has an inline citation. No hallucination. No filler.

## What Makes It Different

| Standard Research Tool | Nexus Research |
|---|---|
| Reads search snippets only | Reads full page content |
| One generic search query | Tailored query based on your answers |
| Single retrieval step | 3 semantic searches from different angles |
| No source grounding | Every claim cited with real URL |
| Static knowledge base | Built fresh from real pages each session |

## Tech Stack

- **Agent Framework:** smolagents
- **LLM:** Gemini 2.5 Flash
- **Vector Database:** ChromaDB with sentence-transformers
- **Embeddings:** all-MiniLM-L6-v2 (runs locally, free)
- **Search:** DuckDuckGo
- **Web Reading:** VisitWebpageTool
- **Language:** Python 3.11+

## Setup

```bash
git clone https://github.com/qasimmansoori/nexus-research.git
cd nexus-research

python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

pip install -r requirements.txt
```

Create `.env` file:
```
GEMINI_API_KEY=your_key_here
```

Get free Gemini key at [aistudio.google.com](https://aistudio.google.com)

## Run

```bash
python rag_build.py
```

Type any research topic. The agent will ask you 1-3 questions, then research autonomously.

Output is saved as `research_report.md` — open in any markdown viewer.

## Example Session

```
> python rag_build.py

Nexus Research: What aspect interests you most — technical, business, or scientific?
You: technical deep dive

Nexus Research: Beginner overview or deep technical analysis?
You: deep technical

[Agent searches, reads 5 pages, queries KB 3 times]

Report saved to research_report.md ✓
```

---

Built while learning agentic AI from scratch. Every commit is real progress.

**Related:** [ai-agents-from-scratch](https://github.com/qasimmansoori/ai-agents-from-scratch)