"""Streamlit 可视化界面入口。"""

from __future__ import annotations

from html import escape
from pathlib import Path
import re

import streamlit as st

from agent.runner import ResearchAgent


st.set_page_config(
    page_title="个人研究助理",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "浅色"

is_dark_mode = st.session_state.theme_mode == "深色"
theme_tokens = {
    "app_bg": "#08111f" if is_dark_mode else "#f6f8fc",
    "app_bg_2": "#111827" if is_dark_mode else "#ffffff",
    "sidebar_bg": "#0b1220" if is_dark_mode else "#ffffff",
    "surface": "rgba(17, 24, 39, .88)" if is_dark_mode else "rgba(255, 255, 255, .94)",
    "surface_strong": "rgba(30, 41, 59, .94)" if is_dark_mode else "rgba(255, 255, 255, .98)",
    "surface_subtle": "rgba(15, 23, 42, .74)" if is_dark_mode else "rgba(248, 250, 252, .98)",
    "input_bg": "#111827" if is_dark_mode else "#ffffff",
    "button_bg": "#2563eb" if is_dark_mode else "#2563eb",
    "button_hover": "#1d4ed8" if is_dark_mode else "#1d4ed8",
    "border": "rgba(226, 232, 240, .16)" if is_dark_mode else "rgba(203, 213, 225, .78)",
    "border_strong": "rgba(226, 232, 240, .28)" if is_dark_mode else "rgba(148, 163, 184, .45)",
    "text": "#f8fafc" if is_dark_mode else "#0f172a",
    "muted": "#a8b3c7" if is_dark_mode else "#64748b",
    "muted_2": "#cbd5e1" if is_dark_mode else "#475569",
    "accent": "#60a5fa" if is_dark_mode else "#2563eb",
    "accent_soft": "rgba(96, 165, 250, .16)" if is_dark_mode else "rgba(37, 99, 235, .08)",
    "search": "#60a5fa" if is_dark_mode else "#2563eb",
    "fetch": "#a78bfa" if is_dark_mode else "#7c3aed",
    "write": "#22c55e" if is_dark_mode else "#16a34a",
    "done": "#22c55e" if is_dark_mode else "#16a34a",
    "done_bg": "rgba(34, 197, 94, .13)" if is_dark_mode else "rgba(240, 253, 244, .96)",
    "error": "#f87171" if is_dark_mode else "#dc2626",
    "error_bg": "rgba(248, 113, 113, .14)" if is_dark_mode else "rgba(254, 242, 242, .96)",
    "shadow": "0 20px 52px rgba(0, 0, 0, .34)" if is_dark_mode else "0 18px 46px rgba(15, 23, 42, .08)",
    "shadow_soft": "0 10px 28px rgba(0, 0, 0, .22)" if is_dark_mode else "0 10px 28px rgba(15, 23, 42, .06)",
}

style_css = """
    <style>
    :root {
        --app-bg: __app_bg__;
        --app-bg-2: __app_bg_2__;
        --sidebar-bg: __sidebar_bg__;
        --surface: __surface__;
        --surface-strong: __surface_strong__;
        --surface-subtle: __surface_subtle__;
        --input-bg: __input_bg__;
        --button-bg: __button_bg__;
        --button-hover: __button_hover__;
        --border: __border__;
        --border-strong: __border_strong__;
        --text: __text__;
        --muted: __muted__;
        --muted-2: __muted_2__;
        --accent: __accent__;
        --accent-soft: __accent_soft__;
        --search: __search__;
        --fetch: __fetch__;
        --write: __write__;
        --done: __done__;
        --done-bg: __done_bg__;
        --error: __error__;
        --error-bg: __error_bg__;
        --shadow: __shadow__;
        --shadow-soft: __shadow_soft__;
    }

    .stApp {
        background:
            radial-gradient(circle at 16% 8%, var(--accent-soft), transparent 28rem),
            radial-gradient(circle at 92% 14%, rgba(124, 58, 237, .08), transparent 24rem),
            linear-gradient(135deg, var(--app-bg) 0%, var(--app-bg-2) 100%) !important;
        color: var(--text) !important;
    }

    .stApp > header {
        background: transparent !important;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background: transparent !important;
        color: var(--text) !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div {
        background: var(--sidebar-bg) !important;
        color: var(--text) !important;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] section,
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        background: transparent !important;
        color: var(--text) !important;
    }

    .main-header {
        padding: 1.4rem 0 1rem;
    }

    .main-title {
        font-size: 2.55rem;
        font-weight: 780;
        line-height: 1.1;
        color: var(--text);
        letter-spacing: 0;
    }

    .main-subtitle {
        color: var(--muted);
        margin-top: .65rem;
        max-width: 52rem;
        font-size: 1rem;
    }

    .metric-card,
    .surface {
        border: 1px solid var(--border);
        background: var(--surface);
        border-radius: 14px;
        box-shadow: var(--shadow);
        backdrop-filter: blur(14px);
    }

    .metric-card {
        padding: 1rem 1.05rem;
        min-height: 5.2rem;
    }

    .metric-label {
        color: var(--muted);
        font-size: .78rem;
    }

    .metric-value {
        color: var(--text);
        font-size: 1.05rem;
        font-weight: 680;
        margin-top: .35rem;
    }

    .surface {
        padding: 1rem;
    }

    .event-card {
        border-left: 4px solid var(--accent);
        border-top: 1px solid var(--border);
        border-right: 1px solid var(--border);
        border-bottom: 1px solid var(--border);
        background: var(--surface-strong);
        border-radius: 14px;
        padding: .95rem 1.05rem;
        margin: .55rem 0 .65rem;
        box-shadow: var(--shadow-soft);
    }

    .event-card.search {
        border-left-color: var(--search);
    }

    .event-card.fetch {
        border-left-color: var(--fetch);
    }

    .event-card.write {
        border-left-color: var(--write);
    }

    .event-card.done {
        border-left-color: var(--done);
        background: var(--done-bg);
    }

    .event-card.error {
        border-left-color: var(--error);
        background: var(--error-bg);
    }

    .event-title {
        color: var(--text);
        font-weight: 700;
        margin-bottom: .28rem;
    }

    .event-body {
        color: var(--muted-2);
        font-size: .9rem;
        line-height: 1.6;
    }

    .report-path {
        background: var(--done-bg);
        color: var(--text);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: .75rem .9rem;
        margin: .75rem 0 1rem;
        font-size: .92rem;
    }

    .detail-line {
        color: var(--text);
        line-height: 1.7;
        margin-bottom: .45rem;
    }

    .detail-label {
        color: var(--muted);
        font-size: .85rem;
        font-weight: 650;
    }

    .detail-block {
        border: 1px solid var(--border);
        background: var(--surface-subtle);
        border-radius: 12px;
        padding: .8rem .9rem;
        margin-bottom: .75rem;
    }

    h1, h2, h3, h4, h5, h6, p, li, label, span,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] * {
        color: var(--text);
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] *,
    small {
        color: var(--muted) !important;
    }

    div[data-testid="stForm"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 16px !important;
        padding: 1rem 1rem 1.1rem !important;
        box-shadow: var(--shadow) !important;
    }

    div[data-testid="stTextArea"] textarea {
        background: var(--input-bg) !important;
        color: var(--text) !important;
        border: 1px solid var(--border-strong) !important;
        border-radius: 12px !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, .03);
    }

    div[data-testid="stTextArea"] textarea::placeholder {
        color: var(--muted) !important;
        opacity: .88;
    }

    div[data-testid="stTextArea"] textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 3px var(--accent-soft) !important;
    }

    .stButton > button,
    div[data-testid="stFormSubmitButton"] button {
        background: var(--button-bg) !important;
        color: #ffffff !important;
        border: 1px solid var(--button-bg) !important;
        border-radius: 12px !important;
        padding: .62rem 1rem !important;
        font-weight: 700 !important;
        box-shadow: var(--shadow-soft) !important;
        transition: transform .16s ease, box-shadow .16s ease, background .16s ease;
    }

    .stButton > button:hover,
    div[data-testid="stFormSubmitButton"] button:hover {
        background: var(--button-hover) !important;
        border-color: var(--button-hover) !important;
        color: #ffffff !important;
        transform: translateY(-1px);
        box-shadow: var(--shadow) !important;
    }

    .stButton > button:active,
    div[data-testid="stFormSubmitButton"] button:active {
        transform: translateY(0);
    }

    [data-testid="stExpander"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        box-shadow: var(--shadow-soft) !important;
        overflow: hidden;
        margin: .25rem 0 .9rem;
    }

    [data-testid="stExpander"] details,
    [data-testid="stExpander"] details > summary,
    [data-testid="stExpander"] div[role="button"] {
        background: var(--surface) !important;
        color: var(--text) !important;
    }

    [data-testid="stExpander"] summary {
        background: var(--surface) !important;
        color: var(--text) !important;
        border-radius: 14px !important;
        padding: .72rem .9rem !important;
    }

    [data-testid="stExpander"] summary:hover {
        background: var(--surface-subtle) !important;
    }

    [data-testid="stExpanderDetails"] {
        background: var(--surface-strong) !important;
        color: var(--text) !important;
        border-top: 1px solid var(--border) !important;
        padding: .85rem .9rem !important;
    }

    [data-testid="stExpander"] svg,
    [data-testid="stSidebar"] svg {
        color: var(--text) !important;
        fill: currentColor !important;
    }

    [data-testid="stAlert"] {
        background: var(--surface-subtle) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        box-shadow: var(--shadow-soft) !important;
    }

    [data-testid="stAlert"] * {
        color: var(--text) !important;
    }

    [data-testid="stCodeBlock"],
    pre,
    code {
        background: var(--surface-subtle) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }

    [data-testid="stRadio"] label,
    [data-testid="stRadio"] p,
    [data-testid="stRadio"] span {
        color: var(--text) !important;
    }

    [data-baseweb="radio"] {
        background: var(--surface-subtle) !important;
        border-radius: 999px !important;
    }

    [data-testid="stSidebar"] .stButton > button {
        background: var(--surface-strong) !important;
        border-color: var(--border-strong) !important;
        color: var(--text) !important;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: var(--accent-soft) !important;
        border-color: var(--accent) !important;
        color: var(--text) !important;
    }

    hr {
        border-color: var(--border) !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--surface) !important;
        border-color: var(--border) !important;
        border-radius: 14px !important;
    }

    [data-testid="stChatMessage"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        box-shadow: var(--shadow-soft) !important;
    }

    [data-testid="stChatMessage"] * {
        color: var(--text) !important;
    }

    a {
        color: var(--accent) !important;
    }
    </style>
    """

for key, value in theme_tokens.items():
    style_css = style_css.replace(f"__{key}__", value)

st.markdown(
    style_css,
    unsafe_allow_html=True,
)


def get_agent() -> ResearchAgent | None:
    """从 session_state 取 Agent，没有则初始化。"""
    if "agent" not in st.session_state:
        try:
            st.session_state.agent = ResearchAgent()
        except Exception as exc:
            st.error(f"启动失败：{exc}")
            return None
    return st.session_state.agent


def extract_saved_path(text: str) -> str | None:
    """从工具返回文本中提取报告保存路径。"""
    match = re.search(r"已保存至\s+(.+)$", text.strip())
    if match:
        return match.group(1)
    return None


def tool_title(name: str) -> str:
    """把工具名转成中文阶段名。"""
    labels = {
        "web_search": "搜索资料",
        "url_fetch": "阅读网页",
        "file_write": "保存报告",
    }
    return labels.get(name, "执行工具")


def tool_body(event: dict) -> str:
    """生成给用户看的中文工具说明，隐藏原始字段名。"""
    tool_input = event.get("input", {})
    name = event.get("name")
    result = str(event.get("result", ""))

    if name == "web_search":
        query = escape(str(tool_input.get("query", "未提供关键词")))
        if result.startswith("错误") or result.startswith("搜索失败"):
            return f"搜索关键词：{query}<br>搜索结果：{escape(result)}"
        count = len(parse_search_results(result))
        count_text = f"共整理出 {count} 条搜索结果。" if count else "搜索完成。"
        return f"搜索关键词：{query}<br>{count_text}点击下方展开查看标题、链接和摘要。"

    if name == "url_fetch":
        url = escape(str(tool_input.get("url", "未提供网址")))
        return f"正在阅读来源：{url}<br>正文已提取，点击下方展开查看完整内容。"

    if name == "file_write":
        saved_path = extract_saved_path(result)
        if saved_path:
            return f"研究完毕，报告已输出在：{escape(saved_path)}"
        return f"正在保存研究报告。{escape(result)}"

    return escape(result)


def parse_search_results(result: str) -> list[dict[str, str]]:
    """把 Tavily 搜索结果文本拆成标题、链接、摘要。"""
    records = []
    blocks = re.split(r"\n\s*\n", result.strip())
    for block in blocks:
        title_match = re.search(r"标题：(.+)", block)
        url_match = re.search(r"URL：(.+)", block)
        summary_match = re.search(r"摘要：([\s\S]+)", block)
        if title_match or url_match or summary_match:
            records.append(
                {
                    "title": title_match.group(1).strip() if title_match else "无标题",
                    "url": url_match.group(1).strip() if url_match else "",
                    "summary": summary_match.group(1).strip() if summary_match else "无摘要",
                }
            )
    return records


def render_tool_detail(event: dict) -> None:
    """渲染工具调用的可展开完整详情。"""
    name = event.get("name")
    result = str(event.get("result", ""))

    if name == "web_search":
        with st.expander("展开查看完整搜索结果", expanded=False):
            records = parse_search_results(result)
            if not records:
                st.write(result)
                return
            for index, record in enumerate(records, start=1):
                st.markdown(
                    f"""
                    <div class="detail-block">
                        <div class="detail-line"><span class="detail-label">结果 {index}</span></div>
                        <div class="detail-line"><span class="detail-label">标题：</span>{escape(record["title"])}</div>
                        <div class="detail-line"><span class="detail-label">链接：</span>{escape(record["url"])}</div>
                        <div class="detail-line"><span class="detail-label">摘要：</span>{escape(record["summary"])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        return

    if name == "url_fetch":
        with st.expander("展开查看网页正文", expanded=False):
            st.markdown(
                f"""
                <div class="detail-block">
                    <div class="detail-line"><span class="detail-label">正文：</span>{escape(result)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        return

    if name != "file_write":
        with st.expander("展开查看完整结果", expanded=False):
            st.write(result)


def render_event(event: dict) -> None:
    """渲染一次迭代、工具调用或完成事件。"""
    if event["type"] == "iteration":
        st.markdown(
            f"""
            <div class="event-card">
                <div class="event-title">第 {event["iteration"]} 轮研究</div>
                <div class="event-body">正在判断信息缺口，并决定下一步搜索、阅读或写入报告。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif event["type"] == "tool":
        title = tool_title(event["name"])
        body = tool_body(event)
        event_name = event.get("name")
        class_map = {
            "web_search": "event-card search",
            "url_fetch": "event-card fetch",
            "file_write": "event-card write done",
        }
        card_class = class_map.get(event_name, "event-card")
        if str(event.get("result", "")).startswith(("错误", "搜索失败", "抓取失败", "写入失败")):
            card_class = "event-card error"
        st.markdown(
            f"""
            <div class="{card_class}">
                <div class="event-title">{title}</div>
                <div class="event-body">{body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_tool_detail(event)
    elif event["type"] == "final":
        path = escape(event.get("report_path") or "界面下方")
        st.markdown(
            f"""
            <div class="event-card done">
                <div class="event-title">研究完毕</div>
                <div class="event-body">报告已输出在：{path}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_events(placeholder, events: list[dict]) -> None:
    """刷新研究详情过程。"""
    placeholder.empty()
    with placeholder.container():
        for item in events:
            render_event(item)


def read_report_from_path(path_text: str | None) -> str | None:
    """读取保存后的报告内容。"""
    if not path_text:
        return None

    path = Path(path_text)
    if not path.is_absolute():
        path = Path.cwd() / path
    if path.exists() and path.is_file():
        return path.read_text(encoding="utf-8")
    return None


if "history" not in st.session_state:
    st.session_state.history = []
if "last_events" not in st.session_state:
    st.session_state.last_events = []
if "report_markdown" not in st.session_state:
    st.session_state.report_markdown = ""
if "report_path" not in st.session_state:
    st.session_state.report_path = ""

st.markdown(
    """
    <div class="main-header">
        <div class="main-title">个人研究助理</div>
        <div class="main-subtitle">输入研究主题后，系统会自动搜索资料、阅读网页、整理要点，并生成可保存的结构化研究报告。</div>
    </div>
    """,
    unsafe_allow_html=True,
)

metric_cols = st.columns(4)
with metric_cols[0]:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">研究模型</div><div class="metric-value">深度求索 V4 Pro</div></div>',
        unsafe_allow_html=True,
    )
with metric_cols[1]:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">资料检索</div><div class="metric-value">每轮最多 5 条结果</div></div>',
        unsafe_allow_html=True,
    )
with metric_cols[2]:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">报告格式</div><div class="metric-value">结构化文档</div></div>',
        unsafe_allow_html=True,
    )
with metric_cols[3]:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">继续追问</div><div class="metric-value">保留上下文</div></div>',
        unsafe_allow_html=True,
    )

with st.sidebar:
    st.header("研究控制台")
    st.caption("密钥从本地配置读取；报告会自动保存到输出目录。")
    st.radio(
        "界面模式",
        ["浅色", "深色"],
        key="theme_mode",
        horizontal=True,
    )
    if st.button("新建会话", use_container_width=True):
        for key in ("agent", "history", "last_events", "report_markdown", "report_path"):
            st.session_state.pop(key, None)
        st.rerun()
    st.divider()
    st.write("本地启动命令")
    st.code("streamlit run app.py", language="bash")

st.subheader("研究输入")
with st.form("research_form", clear_on_submit=True):
    query = st.text_area(
        "研究主题或追问",
        height=140,
        placeholder="例如：人工智能代理在教育行业的应用趋势",
        label_visibility="collapsed",
    )
    submitted = st.form_submit_button("开始研究 / 继续追问", use_container_width=True)

st.subheader("研究详情")
events_placeholder = st.empty()

if st.session_state.get("last_events"):
    render_events(events_placeholder, st.session_state.last_events)
else:
    events_placeholder.info("提交研究主题后，这里会按时间顺序显示搜索、阅读和保存进度。")

if submitted:
    if not query.strip():
        st.warning("请输入研究主题或追问。")
    else:
        agent = get_agent()
        if agent:
            events: list[dict] = []
            saved_report_path = ""

            def collect_event(event: dict) -> None:
                saved_path_from_event = extract_saved_path(str(event.get("result", "")))
                if saved_path_from_event:
                    event["report_path"] = saved_path_from_event
                events.append(event)
                render_events(events_placeholder, events)

            with st.spinner("正在研究中，请稍候..."):
                result = agent.ask(query.strip(), on_event=collect_event)

            for event in events:
                path = event.get("report_path") or extract_saved_path(str(event.get("result", "")))
                if path:
                    saved_report_path = path

            st.session_state.last_events = events
            st.session_state.history.append({"role": "user", "content": query.strip()})
            if result["status"] == "completed":
                report_text = read_report_from_path(saved_report_path) or result["text"]
                st.session_state.report_path = saved_report_path
                st.session_state.report_markdown = report_text
                final_event = {
                    "type": "final",
                    "report_path": saved_report_path or "下方报告预览区",
                }
                st.session_state.last_events = events + [final_event]
                render_events(events_placeholder, st.session_state.last_events)
                st.session_state.history.append({"role": "assistant", "content": report_text})
            elif result["status"] == "max_iterations":
                st.warning("已达到 MAX_ITERATIONS 上限，请调大配置后继续。")
            elif result["status"] == "error":
                st.error(f"调用深度求索模型失败：{result.get('error')}")
            else:
                st.warning(f"模型停止：{result.get('stop_reason')}")

st.divider()
st.subheader("研究报告")
with st.container(border=True):
    if st.session_state.report_path:
        st.markdown(
            f'<div class="report-path">报告已输出在：{escape(st.session_state.report_path)}</div>',
            unsafe_allow_html=True,
        )
    if st.session_state.report_markdown:
        st.markdown(st.session_state.report_markdown)
    else:
        st.info("暂无报告。完成一次研究后，完整报告会显示在这里。")

with st.expander("追问记录", expanded=False):
    if st.session_state.history:
        for message in st.session_state.history:
            label = "用户" if message["role"] == "user" else "研究助理"
            st.markdown(f"**{label}：**")
            if message["role"] == "assistant":
                st.markdown(message["content"])
            else:
                st.write(message["content"])
    else:
        st.write("暂无追问记录。")
