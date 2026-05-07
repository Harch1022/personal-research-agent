# Personal Research Agent

个人研究助理工具。用户输入研究主题后，Agent 会调用 DeepSeek V4 Pro 进行 ReAct 循环，自动搜索、抓取网页、整理信息，并输出结构化 Markdown 报告。报告可保存到 `outputs/` 目录，生成后还支持继续追问。项目同时支持 CLI 和 Streamlit 可视化界面。

## 功能

- 多轮网络搜索：通过 Tavily 搜索前 5 条结果
- 网页正文抓取：通过 httpx 抓取页面 body 文本
- 报告保存：通过 `file_write` 工具写入 Markdown 文件
- 搜索去重：同一关键词重复搜索时自动跳过
- 追问对话：报告生成后可继续补充研究
- 终端美化：使用 rich 输出轮次、工具调用和 Markdown 报告
- 可视化界面：使用 Streamlit 展示研究输入、实时过程和报告记录

## 安装

建议使用 Python 3.11 或更高版本，并在虚拟环境中安装依赖。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 配置

复制环境变量模板：

```bash
cp .env.example .env
```

编辑 `.env`：

```bash
DEEPSEEK_API_KEY=your_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/anthropic
MODEL_NAME=deepseek-v4-pro
TAVILY_API_KEY=your_key_here
MAX_ITERATIONS=10
OUTPUT_DIR=./outputs
```

## CLI 运行

```bash
python main.py
```

启动后输入研究主题，例如：

```text
请输入研究主题：AI Agent 在企业知识管理中的应用趋势
```

程序会实时打印每轮工具调用信息，并在最终生成 Markdown 报告后询问是否继续追问。

## 可视化界面

```bash
streamlit run app.py
```

打开 Streamlit 给出的本地地址后，可以在页面中输入研究主题、查看每轮工具调用摘要，并继续追问同一研究会话。

## 示例输出截图

> 截图占位符：运行 `python main.py` 后，可在这里补充终端输出截图。

截图占位符：可在运行成功后补充终端截图。

## 项目结构

```text
research_agent/
├── .env.example
├── requirements.txt
├── README.md
├── main.py
├── app.py
├── agent/
│   ├── __init__.py
│   ├── runner.py
│   ├── tools.py
│   ├── memory.py
│   └── prompts.py
└── outputs/
```

`outputs/` 会在首次写入报告时自动创建。
