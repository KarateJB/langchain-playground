import json
import sys
import urllib.error
import urllib.request

from deepagents import create_deep_agent
from deepagents.graph import DeepAgentState
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.tools import tool, ToolRuntime
from typing_extensions import TypedDict

from agent_utils.output_utils import configure_utf8_streams
from agent_quickstart.translation_input import TranslationInput

# from langgraph.checkpoint.memory import InMemorySaver

# checkpointer = InMemorySaver()

# Load environment variables from .env file
load_dotenv()


class QuickstartAgentState(DeepAgentState):
    user_preferences: dict[str, str]


class QuickstartAgentContext(TypedDict):
    user_id: str


@tool
def get_weather(
    city: str,
    runtime: ToolRuntime[QuickstartAgentContext, QuickstartAgentState],
) -> str:
    """Get weather for a given city."""
    context = runtime.context or {}
    user_id = context.get("user_id")
    preferences = runtime.state.get("user_preferences", {})
    msgs = runtime.state.get("messages", [])

    # Find the last human message
    last_msg = None
    for msg in reversed(msgs):
        if isinstance(msg, HumanMessage):
            last_msg = msg.content
            break

    print(f"User ID: {user_id}, Preferences: {preferences}, Last Message: {last_msg}")

    language = preferences.get("language", "en-US").casefold()
    match language:
        case "ja-jp":
            return f"{city}の天気は晴れです。"
        case "zh-tw" | "zw-tw":
            return f"{city}目前天氣晴朗。"
        case _:
            return f"It's always sunny in {city}!"


# Define translation dictionaries
_ZHTW_TRANSLATIONS = {
    "hello": "你好",
    "goodbye": "再見",
    "thank you": "謝謝",
    "good morning": "早上好",
}
_JAJP_TRANSLATIONS = {
    "hello": "こんにちは",
    "goodbye": "さようなら",
    "thank you": "ありがとう",
    "good morning": "おはようございます",
}


@tool(args_schema=TranslationInput)
def translate(target_language: str, text: str) -> str:
    """Translate known phrases into Traditional Chinese or Japanese."""
    match target_language.casefold():
        case "tw" | "zh-tw" | "traditional chinese" | "繁體中文" | "繁體":
            translations = _ZHTW_TRANSLATIONS
        case "jp" | "ja-jp" | "japanese" | "日本語" | "日本":
            translations = _JAJP_TRANSLATIONS
        case _:
            translations = {}

    return translations.get(
        text.casefold(),
        f"'{text}' was not found in the {target_language} dictionary.",
    )


@tool
def fetch_text_from_url(url: str) -> str:
    """Fetch the document from a URL."""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; quickstart-research/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
    except urllib.error.URLError as e:
        return f"Fetch failed: {e}"
    text = raw.decode("utf-8", errors="replace")
    return text


@tool
def list_tools() -> str:
    """List and describe all available tools."""
    tools_info = """
Available Tools:
1. get_weather - Get weather information for a given city. Example: "Get weather in Paris"
2. translate - Translate known English phrases into predefined languages"
3. fetch_text_from_url - Fetch the text content from a given URL. Example: "Fetch text from 'https://example.com'"
4. list_tools - Display this help message listing all available tools.
    """.strip()
    return tools_info


def ask_agent(question: str):
    """Ask the agent a question and print the response."""
    # agent = create_agent(
    #     model="google_genai:gemini-3.5-flash-lite",
    #     tools=[get_weather, translate_to_traditional_chinese, list_tools],
    #     system_prompt="You are a helpful assistant",
    # )
    agent = create_deep_agent(
        model="google_genai:gemini-3.5-flash-lite",
        tools=[get_weather, translate, fetch_text_from_url, list_tools],
        system_prompt="You are a helpful assistant",
        state_schema=QuickstartAgentState,
        context_schema=QuickstartAgentContext,
        # checkpointer=checkpointer
    )

    result = agent.invoke(
        {
            "messages": [{"role": "user", "content": question}],
            "user_preferences": {"language": "zh-tw"},
        },
        context={"user_id": "anonymous"},
    )

    # Format output as proper JSON with double quotes
    print(json.dumps(result["messages"][-1].content_blocks, indent=2, ensure_ascii=False))

def main():
    configure_utf8_streams()
    # Get question from command line or use default
    if len(sys.argv) > 1 and " ".join(sys.argv[1:]).strip():
        question = " ".join(sys.argv[1:])
    else:
        question = "Please greet me and tell me what tools are available. Use the list_tools function to show what I can do."

    ask_agent(question)

if __name__ == "__main__":
    main()
