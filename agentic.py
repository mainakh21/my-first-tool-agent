# agent.py
import urllib.request
import json
from config import OLLAMA_URL, MODEL, SYSTEM_PROMPT
from tools import TOOLS, run_tool

# --- HTTP helper ---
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

# --- Agent loop ---
def run_agent(user_message, history):
    # System prompt injected here — every turn, before history
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [
        {"role": "user", "content": user_message}
    ]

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
            messages.append({"role": "assistant", "content": msg["content"]})
            return messages

# --- Chat loop ---
if __name__ == "__main__":
    print("Agent ready. Type 'exit' to quit.\n")
    conversation_history = []
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("exit", "quit"):
            break
        if user_input:
            conversation_history = run_agent(user_input, conversation_history)