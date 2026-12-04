# Multi-Agent Research System

[![tests](https://github.com/abhi-aks/Multiagent-research-system/actions/workflows/tests.yml/badge.svg)](https://github.com/abhi-aks/Multiagent-research-system/actions/workflows/tests.yml)
Give it a topic. It searches the web, reads the most relevant page, writes a structured report with sources, and then a second LLM reviews the report and gives it a score with strengths and gaps.

Built with **LangChain 1.x**, **Groq** (`openai/gpt-oss-20b`), **Exa** search and **BeautifulSoup**.

## How it works

```mermaid
flowchart LR
    T[Topic] --> S[Search agent<br/>tool: web_search via Exa]
    S -->|5 titles + URLs| R[Reader agent<br/>tool: scrape_url]
    R -->|text of the most relevant page| W[Writer chain<br/>prompt + LLM]
    S -->|search results| W
    W -->|report| C[Critic chain<br/>prompt + LLM]
    C --> F[Score /10, strengths,<br/>areas to improve, verdict]
```

| Step | Component | What it does |
|---|---|---|
| 1 | **Search agent** (`create_agent` + `web_search` tool) | Calls the Exa API and returns the top 5 results (title and URL). |
| 2 | **Reader agent** (`create_agent` + `scrape_url` tool) | Picks the most relevant URL from the results and scrapes it: removes scripts, styles, navigation and footers, keeps up to 3,000 characters of text. |
| 3 | **Writer chain** (prompt, LLM, output parser) | Writes the report: introduction, at least 3 key findings, conclusion, sources. |
| 4 | **Critic chain** (prompt, LLM, output parser) | Reviews the report and returns a score out of 10, strengths, areas to improve and a one-line verdict. |

Steps 1 and 2 are **agents**: the LLM decides when and how to call its tool. Steps 3 and 4 are fixed **chains**: one prompt, one LLM call, no tools. All four use the same Groq-hosted model at temperature 0.

## Project structure

```
tools.py      web_search (Exa) and scrape_url (requests + BeautifulSoup) as LangChain tools
agents.py     the LLM, the two agents, the writer and critic chains
pipeline.py   runs the four steps in order and passes results between them
tests/        offline tests for the scraper (no internet or API keys needed)
```

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then add your EXA_API_KEY and GROQ_API_KEY
python pipeline.py
```

Enter a topic when asked. Each step's output is printed to the console.

## Limitations

This is a learning project. Known limits:

- **One page is read in depth.** The reader agent scrapes a single URL; the other four results reach the writer only as titles and URLs.
- **Truncation.** Search results are cut to 800 characters before the reader sees them; scraped pages are cut to 3,000 characters.
- **The critic only reports.** Its score is not used to revise the report, and it has not been checked against human ratings.
- **Tests cover the scraper only.** The agents and chains call live APIs and are not tested yet.

## Planned improvements

- Revise the report automatically when the critic's score is below a threshold (a writer-critic loop).
- Scrape the top 3 results instead of one.
- Build a small test set of topics with my own ratings and measure how closely the critic's scores match them.
- Return structured output (JSON) from the critic so the score can be used in code.
