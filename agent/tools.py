"""Agent 工具定义、Anthropic tool schema 与统一执行入口。"""

import os
import re
from pathlib import Path
from html.parser import HTMLParser

import httpx
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


class BodyTextParser(HTMLParser):
    """从 HTML 的 body 标签中提取可读文本。"""

    def __init__(self) -> None:
        super().__init__()
        self._in_body = False
        self._skip_depth = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "body":
            self._in_body = True
        if self._in_body and tag in {"script", "style", "noscript"}:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if self._in_body and tag in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1
        if tag == "body":
            self._in_body = False

    def handle_data(self, data: str) -> None:
        if self._in_body and self._skip_depth == 0:
            text = data.strip()
            if text:
                self._parts.append(text)

    def get_text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self._parts)).strip()


def web_search(query: str) -> str:
    """调用 Tavily 搜索并返回前 5 条结果。"""
    try:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key or api_key.strip() == "your_key_here":
            return "错误：未配置有效的 TAVILY_API_KEY。DeepSeek API Key 只用于模型调用，网络搜索需要单独的 Tavily API Key。"

        client = TavilyClient(api_key=api_key)
        response = client.search(query=query, max_results=5)
        results = response.get("results", [])
        if not results:
            return "未找到相关搜索结果。"

        formatted_results = []
        for item in results[:5]:
            title = item.get("title", "无标题")
            url = item.get("url", "无 URL")
            summary = item.get("content", "无摘要")
            formatted_results.append(f"标题：{title}\nURL：{url}\n摘要：{summary}")

        return "\n\n".join(formatted_results)
    except Exception as exc:
        return f"搜索失败：{exc}"


def url_fetch(url: str) -> str:
    """抓取 URL 页面 body 文本并截断至 2000 字符。"""
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            )
        }
        with httpx.Client(timeout=15.0, follow_redirects=True, headers=headers) as client:
            response = client.get(url)
            response.raise_for_status()

        parser = BodyTextParser()
        parser.feed(response.text)
        text = parser.get_text()
        if not text:
            return "未能从页面 body 中提取到正文文本。"
        return text[:2000]
    except Exception as exc:
        return f"抓取失败：{exc}"


def file_write(filename: str, content: str) -> str:
    """将报告内容写入 OUTPUT_DIR 下的指定文件。"""
    try:
        output_dir = Path(os.getenv("OUTPUT_DIR", "./outputs"))
        output_dir.mkdir(parents=True, exist_ok=True)

        safe_filename = Path(filename).name
        if not safe_filename:
            return "写入失败：文件名不能为空。"

        file_path = output_dir / safe_filename
        file_path.write_text(content, encoding="utf-8")
        return f"已保存至 {file_path}"
    except Exception as exc:
        return f"写入失败：{exc}"


def execute_tool(name: str, input_dict: dict) -> str:
    """根据工具名统一分发执行。"""
    try:
        if name == "web_search":
            return web_search(query=input_dict.get("query", ""))
        if name == "url_fetch":
            return url_fetch(url=input_dict.get("url", ""))
        if name == "file_write":
            return file_write(
                filename=input_dict.get("filename", ""),
                content=input_dict.get("content", ""),
            )
        return f"未知工具：{name}"
    except Exception as exc:
        return f"工具执行失败：{exc}"


TOOL_SCHEMAS = [
    {
        "name": "web_search",
        "description": "使用 Tavily API 搜索网络信息，返回前 5 条结果的标题、URL 和摘要。",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "搜索关键词或问题。",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "url_fetch",
        "description": "抓取指定 URL 的网页正文，提取 body 文本并截断至 2000 字符。",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "需要抓取的网页 URL。",
                }
            },
            "required": ["url"],
        },
    },
    {
        "name": "file_write",
        "description": "将 Markdown 报告或其他文本内容保存到输出目录。",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "保存的文件名，例如 report.md。",
                },
                "content": {
                    "type": "string",
                    "description": "需要写入文件的文本内容。",
                },
            },
            "required": ["filename", "content"],
        },
    },
]
