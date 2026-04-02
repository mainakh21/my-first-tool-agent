# tools.py
import json

# --- Tool schemas (what the LLM sees) ---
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

# --- Tool implementations ---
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