# Personal Research Agent

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LLM](https://img.shields.io/badge/LLM-DeepSeek%20ReAct-4A90E2)
![License](https://img.shields.io/badge/License-MIT-green.svg)

An autonomous **ReAct research assistant** powered by DeepSeek and Tavily search. Given a research topic, the agent iteratively plans queries, deduplicates repeated searches, fetches full webpage text, synthesizes structured Markdown reports saved to `outputs/`, and supports multi-turn follow-up Q&A via both a **Rich CLI** and a **Streamlit** web interface.

个人研究助理工具。用户输入研究主题后，Agent 会调用 DeepSeek 进行 ReAct 循环，自动搜索、抓取网页、整理信息，并输出结构化 Markdown 报告，支持保存到 `outputs/` 目录及多轮追问。

---

## Architecture

```mermaid
flowchart LR
    U[User Topic / Follow-up] --> A[ReAct Agent Runner]
    A -->|Query Plan| S[Tavily Web Search + Dedup]
    S -->|Top URLs| F[httpx Content Fetcher]
    F -->|Extracted Context| A
    A -->|Structured Report| W[Markdown File Writer]
    A --> UI[Rich CLI / Streamlit UI]
```

---

## Features

- **Multi-Round Web Search**: Queries top 5 results per round via Tavily with automatic keyword deduplication.
- **Full-Page Extraction**: Fetches and cleans webpage body content with `httpx`.
- **Report Persistence**: Saves structured Markdown reports to `outputs/` via `file_write`.
- **Follow-Up Research**: Retains session memory after report generation for iterative deep-dive questions.
- **Dual Interfaces**: Rich-formatted terminal CLI (`main.py`) and interactive Streamlit dashboard (`app.py`).

---

## Installation

Python 3.11+ is recommended:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Copy the environment template and fill in your API keys:

```bash
cp .env.example .env
```

```bash
DEEPSEEK_API_KEY=your_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/anthropic
MODEL_NAME=deepseek-v4-pro
TAVILY_API_KEY=your_key_here
MAX_ITERATIONS=10
OUTPUT_DIR=./outputs
```

## Usage

**CLI mode:**
```bash
python main.py
```

**Streamlit web UI:**
```bash
streamlit run app.py
```

---

## Project Structure

```text
personal-research-agent/
├── agent/
│   ├── __init__.py
│   ├── runner.py      # ReAct loop & tool orchestration
│   ├── tools.py       # Tavily search, httpx fetch, file_write
│   ├── memory.py      # Conversation & search-dedup state
│   └── prompts.py     # System and report templates
├── main.py            # Rich CLI entry point
├── app.py             # Streamlit web UI
├── outputs/           # Saved Markdown reports
├── .env.example
├── requirements.txt
└── LICENSE
```

---

## License

This project is licensed under the [MIT License](./LICENSE).
