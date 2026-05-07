"""ResearchAgent 主循环，负责 DeepSeek ReAct 调用、工具执行和追问对话。"""

import os
from collections.abc import Callable
from typing import Any

import anthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from agent.memory import SessionMemory
from agent.prompts import SYSTEM_PROMPT
from agent.tools import TOOL_SCHEMAS, execute_tool

load_dotenv()

DEFAULT_BASE_URL = "https://api.deepseek.com/anthropic"
DEFAULT_MODEL_NAME = "deepseek-v4-pro"

AgentEventHandler = Callable[[dict[str, Any]], None]


class ResearchAgent:
    """个人研究助理 Agent。"""

    def __init__(self) -> None:
        api_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("未配置 DEEPSEEK_API_KEY，请先复制 .env.example 为 .env 并填写密钥。")

        self.model_name = os.getenv("MODEL_NAME", DEFAULT_MODEL_NAME)
        self.base_url = os.getenv("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL)
        self.client = anthropic.Anthropic(api_key=api_key, base_url=self.base_url)
        self.memory = SessionMemory()
        self.system_prompt = SYSTEM_PROMPT
        self.console = Console()
        self.max_iterations = int(os.getenv("MAX_ITERATIONS", "10"))

    def run(self, topic: str) -> None:
        """运行研究任务，并在报告完成后支持用户追问。"""
        current_input = topic
        while current_input:
            result = self.ask(current_input, on_event=self._print_cli_event)
            if result["status"] == "completed":
                text = result.get("text", "")
                if text:
                    self.console.print(Markdown(text))
                current_input = input("\n追问方向（直接回车退出）：").strip()
                if not current_input:
                    self.console.print("[cyan]会话结束。[/cyan]")
                continue

            if result["status"] == "max_iterations":
                self.console.print(
                    Panel(
                        "已达到 MAX_ITERATIONS 上限，研究循环已优雅退出。你可以调大 .env 中的 MAX_ITERATIONS 后重试。",
                        title="迭代上限",
                        border_style="yellow",
                    )
                )
                return

            if result["status"] == "error":
                self.console.print(f"[bold red]调用 DeepSeek 失败：[/bold red]{result.get('error')}")
                return

            self.console.print(
                f"[yellow]模型以 stop_reason={result.get('stop_reason')} 停止，当前会话结束。[/yellow]"
            )
            return

    def ask(self, text: str, on_event: AgentEventHandler | None = None) -> dict[str, Any]:
        """向 Agent 输入主题或追问，循环执行到产出最终文本或达到上限。"""
        self.memory.add_user(text)

        for iteration in range(1, self.max_iterations + 1):
            self._emit(
                on_event,
                {"type": "iteration", "iteration": iteration, "max_iterations": self.max_iterations},
            )

            try:
                response = self.client.messages.create(
                    model=self.model_name,
                    max_tokens=4096,
                    system=self.system_prompt,
                    tools=TOOL_SCHEMAS,
                    messages=self.memory.get_messages(),
                )
            except Exception as exc:
                return {"status": "error", "error": str(exc)}

            if response.stop_reason == "tool_use":
                self._handle_tool_use(response.content, on_event=on_event)
                continue

            if response.stop_reason == "end_turn":
                self.memory.add_assistant(response.content)
                text_content = self._extract_text(response.content)
                self._emit(on_event, {"type": "final", "text": text_content})
                return {"status": "completed", "text": text_content}

            return {"status": "stopped", "stop_reason": response.stop_reason}

        return {"status": "max_iterations"}

    def _handle_tool_use(self, content: list[Any], on_event: AgentEventHandler | None = None) -> None:
        """保存 assistant 工具调用，并执行所有 tool_use 块。"""
        self.memory.add_assistant(content)

        for block in content:
            if getattr(block, "type", None) != "tool_use":
                continue

            tool_name = block.name
            tool_input = dict(block.input)
            result = self._execute_with_duplicate_guard(tool_name, tool_input)
            self._emit(
                on_event,
                {
                    "type": "tool",
                    "name": tool_name,
                    "input": tool_input,
                    "input_summary": self._summarize_input(tool_input),
                    "result": result,
                    "result_summary": self._truncate(result, 200),
                },
            )
            self.memory.add_tool_result(block.id, result)

    def _execute_with_duplicate_guard(self, tool_name: str, tool_input: dict) -> str:
        """对 web_search 做去重保护，其余工具直接执行。"""
        if tool_name == "web_search":
            query = str(tool_input.get("query", ""))
            if self.memory.is_duplicate_search(query):
                return "（已搜索过，跳过）"
        return execute_tool(tool_name, tool_input)

    @staticmethod
    def _extract_text(content: list[Any]) -> str:
        """提取模型 content 中所有 text 块。"""
        texts = []
        for block in content:
            if getattr(block, "type", None) == "text":
                texts.append(block.text)
        return "\n".join(texts).strip()

    @staticmethod
    def _summarize_input(tool_input: dict) -> str:
        """生成短参数摘要，避免终端输出过长。"""
        parts = []
        for key, value in tool_input.items():
            parts.append(f"{key}={ResearchAgent._truncate(str(value), 80)!r}")
        return ", ".join(parts)

    @staticmethod
    def _truncate(text: str, limit: int) -> str:
        """按指定长度截断文本。"""
        compact_text = " ".join(text.split())
        if len(compact_text) <= limit:
            return compact_text
        return compact_text[:limit] + "..."

    def _print_cli_event(self, event: dict[str, Any]) -> None:
        """将 Agent 事件打印到 CLI。"""
        if event["type"] == "iteration":
            self.console.rule(
                f"[bold cyan]第 {event['iteration']} 轮 / {event['max_iterations']}"
            )
        elif event["type"] == "tool":
            self.console.print(
                f"[bold magenta][工具调用][/bold magenta] {event['name']} {event['input_summary']}"
            )
            self.console.print(f"[green][结果摘要][/green] {event['result_summary']}")

    @staticmethod
    def _emit(on_event: AgentEventHandler | None, event: dict[str, Any]) -> None:
        """向 CLI 或 Web UI 推送运行事件。"""
        if on_event:
            on_event(event)
