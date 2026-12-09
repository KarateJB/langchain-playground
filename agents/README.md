
# LangChain Agents

A LangChain-based agent that uses Google's Gemini model to understand user questions and intelligently use available tools to provide answers.

## Overview

This project demonstrates how LangChain agents work by creating an interactive agent with multiple tools. The agent understands natural language queries and decides which tool to use based on the user's request.

## Prerequisites

- Python 3.11+
- `uv` package manager
- Google API key (set as `GOOGLE_API_KEY` environment variable)

## Setup

1. Install dependencies:

```bash
# 1: Install new packages if not already added
## For agent_quickstart and agent_langgraph
uv add langchain deepagents langchain-google-genai python-dotenv
## Additional packages for agent_langgraph
uv add langgraph-checkpoint-postgres "psycopg[binary]"

# 2: If already in pyproject.toml, just sync
uv sync
```

2. Set your environment variables

The environment variables include:

- Google API key
- PostgreSQL connection settings (only required when database checkpointing is enabled)
- LangSmith (optional)

See "agents/.env.sample" and create "agents/.env" file with the same environment variables. 
Or you can set them in your command line, e.g., to set the `GOOGLE_API_KEY`:

```bash
export GOOGLE_API_KEY="your-api-key-here"  # On Linux/Mac or Bash
set GOOGLE_API_KEY=your-api-key-here  # On Windows CMD
$env:GOOGLE_API_KEY="your-api-key-here"  # On Windows PowerShell
```

---
## Available Tools

The program provides the following agents:
- **Agent Quickstart**: A simple agent that can answer questions by LangChain agent or Deep Agent. The source files are located in `agents/agent_quickstart/`.
- **LangGraph Agent**: A more advanced agent that can use LangGraph to store and retrieve information. The source files are located in `agents/agent_langgraph/`.
- **Skills Agent**: An agent that can load skill instructions as needed. The source files are located in `agents/agent_skills/`.

In addition, the program provides an Agent CLI in `agents/agent_cli/`, which serves as an interactive wrapper around the Skills Agent.


### Agent Quickstart

The LangChain agent has access to the following tools:

1. `get_weather(city)` - Get weather information for a given city.
2. `translate_to_traditional_chinese(text)` - Translate text into Traditional Chinese.
3. `translate(target_language, text)` - Translate text into a requested language (currently supports the included Traditional Chinese and Japanese examples).
4. `fetch_text_from_url(url)` - Fetch the text content from a given URL.
5. `list_tools()` - List all available tools.


### LangGraph Agent

The LangGraph agent supports:

1. `fetch_text_from_url(url)` - Fetches the content of a web page and returns the text.
2. `list_tools()` - Lists the tools available to the agent.
3. Checkpointing with either an in-memory saver or `langgraph.checkpoint.postgres.PostgresSaver`.
4. Thread-based conversation continuity keyed by a `thread_id`.

The agent runs with Google Gemini.
Set `SUPPORT_DB_CHECKPOINTER=true` to store checkpoints in PostgreSQL, allowing the same session to continue across runs for either agent.
By default, checkpoints are kept in memory and are not persisted across program runs.
PostgreSQL connection settings can be provided with the environment variables.

### Skills Agent

The Skills Agent uses a Deep Agent with the Google Gemini model. It discovers skills under `src/agent_skills/skills/`, adds their names and descriptions to the system prompt, and loads the full instructions for a relevant skill only when needed. Its tools include fetching text from a URL, loading a skill, and listing available tools.

The agent supports thread-based conversation continuity. Set `SUPPORT_DB_CHECKPOINTER=true` to use PostgreSQL checkpoints; otherwise, it uses an in-memory checkpointer that does not persist across separate program runs.

---
## Usage

Run the agents from the `agents/` directory.


### Agent Quickstart

#### Default behavior (greeting)

```bash
uv run greeting
```

#### Greeting and tool listing

```bash
uv run python -m agent_quickstart.app
```
This triggers the agent to greet you and show all available tools.

#### Ask a custom question:

Use `uv run python -m agent_quickstart.app` or `uv run agent-quickstart` followed by your question to interact with the agent.  

Example:
```bash
# Ask about weather
uv run python -m agent_quickstart.app "What's the weather in San Francisco?"
# Translation
uv run python -m agent_quickstart.app "Translate 'thank you' to Traditional Chinese"
# Fetch text from URL
uv run agent-quickstart "Please read 'https://www.theprp.com/2026/09/19/news/marc-hudson-steps-back-from-dragonforce-am
id-tinnitus-issues-replacement-announced/' and give me a summary in Traditional Chinese"
```

Or view available tools without asking a specific question:
```bash
uv run agent-quickstart
```

#### Example Conversations

```bash
# Weather query
$ uv run python -m agent_quickstart.main "What's the weather in Tokyo?"

# Translation
$ uv run python -m agent_quickstart.main "Say 'good morning' in Traditional Chinese"

# Tool discovery
$ uv run python -m agent_quickstart.main "List all available tools"
```



### LangGraph Agent

```bash
uv run agent-langgraph --help|-h
```

#### Basic usage

```bash
# Default greeting when no question is provided
uv run agent-langgraph

# Ask a question in the default thread
uv run agent-langgraph "Please greet me and list the tools you can use."

# Use a named thread to keep the same conversation memory across runs
uv run agent-langgraph --thread customer-support "Can you summarize the page at https://example.com?"
```

#### Reuse the same session memory

The agent stores checkpoints in PostgreSQL using the `thread_id` value. If you use the same thread ID again, the agent can continue the same conversation.

```bash
uv run agent-langgraph --thread my-session "I am planning a product launch and want to review the latest AI news."
uv run agent-langgraph --thread my-session "Now give me a short action plan based on the previous discussion."
```

The default thread ID is "default" if the argument `--thread` is skipped.

#### Run the built-in AI news workflow

```bash
uv run agent-langgraph --thread ai-news collect-ai-news
```

- This loads the AI news content and saves a generated summary to a markdown output file while preserving session state for the same thread.
- The initial prompt is from "agents/src/agent_langgraph/contents/collect-ai-news.txt"

#### Example Conversations

```bash
# Start a new thread and ask a question
$ uv run agent-langgraph --thread research "Summarize this article: https://example.com"

# Continue the same conversation later
$ uv run agent-langgraph --thread research "Now turn that summary into bullet points for a presentation."

# Use the default thread
$ uv run agent-langgraph "What tools are available?"

# Generate the AI news summary and keep it in the same thread
$ uv run agent-langgraph collect-ai-news
```



### Skills Agent

The Skills Agent can use custom SKILL files to answer the questions.
It uses progressive disclosure: adds skill names and short descriptions to the system prompt only when needed.
The returned content becomes a tool result in the conversation.
See `discover_skills` and `load_skill`, the system-prompt setup, and the prompt’s instruction to load relevant skills.

Note that we need to configure appropriate read and write permissions for the Deep Agent to access the SKILL files and related scripts. See [Deep Agents - Permissions](https://docs.langchain.com/oss/python/deepagents/permissions).


Put your SKILL files in `src/agent_skills/skills/`, check `src/agent_skills/skills.sample/` for a sample SKILL.

Run the Skills Agent directly for a default greeting or a one-shot question:

```bash
uv run agent-skills
uv run agent-skills "Please show me the tools you support."
uv run agent-skills --thread research "Summarize this page: https://example.com"
```

It support the shortcut commands:
```bash
# Display all shortcut commands
uv run agent-skills commands

# Show author information
uv run agent-skills author

# Collect AI news
uv run agent-skills collect-ai-news

# Collect AI news, convert it to HTML, and post it to Blogger
uv run agent-skills post-ai-news-blog
```

The Blogger workflow uses `src/agent_skills/contents/post-ai-news-blog.txt` and the `post-to-blogger` skill. It may require Blogger OAuth configuration and an authorization code.

### Agent CLI

The separate `agent-cli` command starts with the Skills agent's default greeting and then accepts questions until you type `quit`, `exit` or press Ctrl+C:

```bash
uv run agent-cli
```

The wrapper invokes the existing `agent-skills` command for each turn and uses one thread ID for the session. A unique thread ID is generated by default; pass `--thread` to choose a specific ID:

```bash
uv run agent-cli --thread customer-support
```

The CLI support the shortcut commands from agent-skills, type `/commands` to show the available commands.


Notes:
- Set `APP` in `src/agent_cli/app.py` to select the agent. The selected agent's command must accept `--thread` and an optional question, and print JSON content blocks to stdout.
- The CLI captures and parses the agent's stdout, then displays the text from the content blocks. For example:

```json
[{"type": "text", "text": "The response message for users."}]
```

---
## Manage PostgreSQL Checkpoints

LangGraph's `PostgresSaver` creates the following tables in the `public` schema:

- `checkpoints`: checkpoint snapshots, parent checkpoint IDs, thread IDs, and JSONB metadata.
- `checkpoint_blobs`: serialized channel values referenced by checkpoints.
- `checkpoint_writes`: pending task writes associated with checkpoints.
- `checkpoint_migrations`: schema migration versions applied by `PostgresSaver`.

The SQL file [checkpoint_management.sql](sql/checkpoint_management.sql) lists the tables and provides:

- queries for inspecting each checkpoint table;
- a transaction that deletes all checkpoint, blob, and pending-write data while preserving migration history;
- a datetime-range query for checkpoints whose `metadata.created_at` value falls within an interval.


