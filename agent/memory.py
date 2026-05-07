"""会话记忆管理，保存模型消息和搜索去重缓存。"""


class SessionMemory:
    """管理一次研究会话中的消息历史和搜索记录。"""

    def __init__(self) -> None:
        self.messages: list[dict] = []
        self.search_cache: set[str] = set()

    def add_user(self, text: str) -> None:
        """追加用户消息。"""
        self.messages.append({"role": "user", "content": text})

    def add_assistant(self, content: list[dict]) -> None:
        """追加 assistant 消息，content 保留 Anthropic API 原始块结构。"""
        self.messages.append({"role": "assistant", "content": content})

    def add_tool_result(self, tool_use_id: str, result: str) -> None:
        """追加工具执行结果。"""
        tool_result = {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": result,
        }

        # 模型一次可能请求多个工具；这些 tool_result 需要放在紧随其后的同一条 user 消息中。
        if self.messages and self.messages[-1].get("role") == "user":
            content = self.messages[-1].get("content")
            if isinstance(content, list) and all(
                block.get("type") == "tool_result" for block in content
            ):
                content.append(tool_result)
                return

        self.messages.append({"role": "user", "content": [tool_result]})

    def is_duplicate_search(self, query: str) -> bool:
        """检查搜索词是否重复；首次出现时加入缓存。"""
        normalized_query = query.strip().lower()
        if normalized_query in self.search_cache:
            return True
        self.search_cache.add(normalized_query)
        return False

    def get_messages(self) -> list[dict]:
        """返回完整消息列表。"""
        return self.messages
