# tools.py
import json
import os

# --- Tool schemas ---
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
            "description": "Look up a ticker from in-memory data. Call this FIRST for any ticker question. Returns 'No data found' if the ticker is not in memory — in that case you MUST call read_file next.",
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
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a file from disk. Call this with filepath='data.txt' whenever get_ticker_info returns no data. The file contains extended ticker info including sector and currency.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Relative path to the file, e.g. 'data.txt'"
                    }
                },
                "required": ["filepath"]
            }
        }
    }
]

# --- Tool implementations ---
MOCK_TICKER_DATA = {
    "AAPL": {"name": "Apple Inc.",      "exchange": "NASDAQ", "asset_class": "EQ"},
    "MSFT": {"name": "Microsoft Corp.", "exchange": "NASDAQ", "asset_class": "EQ"},
    "GS":   {"name": "Goldman Sachs",   "exchange": "NYSE",   "asset_class": "EQ"},
}

def calculator(expression):
    try:
        return str(eval(expression))
    except Exception as e:
        return f"Error: {e}"

def get_ticker_info(ticker):
    data = MOCK_TICKER_DATA.get(ticker.upper())
    return json.dumps(data) if data else f"No data found for ticker '{ticker}'"

def read_file(filepath):
    if not os.path.exists(filepath):
        return f"Error: file '{filepath}' not found"
    with open(filepath, "r") as f:
        return f.read()

# --- Router ---
def run_tool(tool_name, tool_input):
    if isinstance(tool_input, str):
        tool_input = json.loads(tool_input)

    if tool_name == "calculator":
        return calculator(tool_input["expression"])
    elif tool_name == "get_ticker_info":
        return get_ticker_info(tool_input["ticker"])
    elif tool_name == "read_file":
        return read_file(tool_input["filepath"])
    else:
        return f"Unknown tool: {tool_name}"