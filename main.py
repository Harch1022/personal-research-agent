"""Personal Research Agent 命令行入口。"""

from rich.console import Console
from rich.panel import Panel

from agent.runner import ResearchAgent


BANNER = r"""
 ____                                _        _                    _
|  _ \ ___  ___  ___  __ _ _ __ ___| |__    / \   __ _  ___ _ __ | |_
| |_) / _ \/ __|/ _ \/ _` | '__/ __| '_ \  / _ \ / _` |/ _ \ '_ \| __|
|  _ <  __/\__ \  __/ (_| | | | (__| | | |/ ___ \ (_| |  __/ | | | |_
|_| \_\___||___/\___|\__,_|_|  \___|_| |_/_/   \_\__, |\___|_| |_|\__|
                                                 |___/
"""


def main() -> None:
    """启动 CLI 并读取用户研究主题。"""
    console = Console()
    console.print(Panel(BANNER, title="Personal Research Agent", border_style="cyan"))

    try:
        topic = input("请输入研究主题：").strip()
        if not topic:
            console.print("[yellow]未输入研究主题，程序退出。[/yellow]")
            return

        agent = ResearchAgent()
        agent.run(topic)
    except KeyboardInterrupt:
        console.print("\n[yellow]已收到 Ctrl+C，程序已退出。[/yellow]")
    except Exception as exc:
        console.print(f"[bold red]启动失败：[/bold red]{exc}")


if __name__ == "__main__":
    main()
