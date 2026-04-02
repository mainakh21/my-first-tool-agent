import urllib.request
import json

# --- 1. Ollama config (no API key needed) ---
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"  # must support tool use; pulled via: ollama pull llama3.2

# --- 2. Define your tools ---
# Ollama uses OpenAI-compatible format: wrap in {"type": "function", "function": {...}}
# and rename "input_schema" -> "parameters"
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Performs basic arithmetic. Use this for any math calculation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A math expression to evaluate. E.g. '42 * 17' or '100 / 4 + 5'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_ticker_info",
            "description": "Returns basic info about a stock ticker symbol.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "The stock ticker symbol, e.g. AAPL, MSFT"
                    }
                },
                "required": ["ticker"]
            }
        }
    }
]

# --- 3. Implement your tools (the actual logic) ---
MOCK_TICKER_DATA = {
    "AAPL": {"name": "Apple Inc.", "exchange": "NASDAQ", "asset_class": "EQ"},
    "MSFT": {"name": "Microsoft Corp.", "exchange": "NASDAQ", "asset_class": "EQ"},
    "GS":   {"name": "Goldman Sachs", "exchange": "NYSE",   "asset_class": "EQ"},
}

def run_tool(tool_name, tool_input):
    """Routes a tool call to the actual implementation."""
    # Ollama sometimes returns arguments as a JSON string instead of a dict
    if isinstance(tool_input, str):
        tool_input = json.loads(tool_input)

    if tool_name == "calculator":
        try:
            result = eval(tool_input["expression"])  # safe for a local demo
            return str(result)
        except Exception as e:
            return f"Error: {e}"

    elif tool_name == "get_ticker_info":
        ticker = tool_input["ticker"].upper()
        data = MOCK_TICKER_DATA.get(ticker)
        if data:
            return json.dumps(data)
        else:
            return f"No data found for ticker '{ticker}'"

# --- 4. HTTP helper (uses only built-in urllib — no pip install needed) ---
def ollama_chat(messages):
    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS,
        "stream": False,
    }).encode()

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"content-type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())

# --- 5. The agent loop (keeps full conversation history for context) ---
def run_agent(user_message, history):
    messages = history + [{"role": "user", "content": user_message}]

    while True:
        response = ollama_chat(messages)
        msg = response["message"]

        # Case 1: LLM wants to call a tool
        if msg.get("tool_calls"):
            messages.append(msg)

            for tool_call in msg["tool_calls"]:
                tool_name  = tool_call["function"]["name"]
                tool_input = tool_call["function"]["arguments"]

                print(f"  [calling tool: {tool_name}({tool_input})]")
                tool_result = run_tool(tool_name, tool_input)
                print(f"  [tool result: {tool_result}]")

                messages.append({
                    "role": "tool",
                    "content": tool_result,
                })

        # Case 2: LLM is done — final answer
        else:
            print(f"\nAgent: {msg['content']}\n")
            # Return updated history so next turn remembers this conversation
            messages.append({"role": "assistant", "content": msg["content"]})
            return messages

# --- 6. Chat loop ---
if __name__ == "__main__":
    print("Agent ready. Type 'exit' to quit.\n")
    conversation_history = []
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("exit", "quit"):
            break
        if user_input:
            conversation_history = run_agent(user_input, conversation_history)