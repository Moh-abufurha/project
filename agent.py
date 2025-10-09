import json, requests
from tools import find_books, create_order, restock_book, update_price, order_status, inventory_summary,log_message,get_connection
import uuid
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.1"
def get_tool_specs():
    return [
        {
            "type": "function",
            "function": {
                "name": "find_books",
                "description": "Search for books by title keywords",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "q": {"type": "string", "description": "Keyword in title to search"}
                    },
                    "required": ["q"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "create_order",
                "description": "Create a new order and reduce stock",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "customer_id": {"type": "integer"},
                        "items": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "isbn": {"type": "string"},
                                    "qty": {"type": "integer"}
                                },
                                "required": ["isbn", "qty"]
                            }
                        }
                    },
                    "required": ["customer_id", "items"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "restock_book",
                "description": "Restock a book by title and quantity",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Book title"},
                        "qty": {"type": "integer", "description": "Quantity to add"}
                    },
                    "required": ["title", "qty"]
                }
            }
        }
    ,
        {
            "type": "function",
            "function": {
                "name": "update_price",
                "description": "Update the price of a book",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "isbn": {"type": "string"},
                        "price": {"type": "number"}
                    },
                    "required": ["isbn", "price"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "order_status",
                "description": "Get details about a specific order",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "order_id": {"type": "integer"}
                    },
                    "required": ["order_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "inventory_summary",
                "description": "Show all books with low stock",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "threshold": {"type": "integer", "description": "Stock threshold to detect low stock"}
                    },
                    "required": []
                }
            }
        }
    ]

def ask_ollama(prompt: str):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "tools": get_tool_specs(),
        "stream": False
    }
    res = requests.post(OLLAMA_URL, json=payload)
    res.raise_for_status()
    return res.json()


#
def chat(user_input: str, session_id=None):
    if not session_id:
        session_id = str(uuid.uuid4())
    log_message(session_id, "user", user_input)

    system_prompt = """
    You are a Library Desk AI agent. Use the tools available to perform actions.
    Always return JSON tool call(s) or respond with message if no tool needed.
    """

    prompt = f"{system_prompt}\nUser: {user_input}\nAnswer:"
    resp = ask_ollama(prompt)

    tool_calls = resp.get("message", {}).get("tool_calls", [])
    if tool_calls:
        results = []
        for call in tool_calls:
            fn_name = call["function"]["name"]
            args = call["function"].get("arguments", {})
            result = None

            if fn_name == "find_books":
                result = find_books(**args)
            elif fn_name == "create_order":
                result = create_order(**args)
            elif fn_name == "restock_book":
                result = restock_book(**args)
            elif fn_name == "update_price":
                result = update_price(**args)
            elif fn_name == "order_status":
                result = order_status(**args)
            elif fn_name == "inventory_summary":
                result = inventory_summary(**args) if args else inventory_summary()
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO tool_calls (session_id, name, args_json, result_json, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, fn_name, json.dumps(args), json.dumps(result), datetime.now().isoformat()))
            conn.commit()
            conn.close()

            results.append({"tool": fn_name, "result": result})
        log_message(session_id, "tool", json.dumps(results))
        return json.dumps(results, indent=5)

    reply = resp.get("message", {}).get("content", "")
    log_message(session_id, "assistant", reply)
    return reply

if __name__ == "__main__":
    print(chat("We sell 3 copies of Clean Code to customer 2 today"))
    print(chat("restock the pragmatic programmer by 10 and list all books by andrew hunt"))
    print(chat("What’s the status of order 3?"))


















#
# def chat(user_input: str):
#     system_prompt = """
# You are a Library Desk AI agent. Use the tools available to perform actions. Always return JSON tool call(s) or respond with message if no tool needed.
# """
#     prompt = f"{system_prompt}\nUser: {user_input}\nAnswer:"
#     resp = ask_ollama(prompt)
#
#     tool_calls = resp.get("message", {}).get("tool_calls", [])
#     if tool_calls:
#         results = []
#
#         for call in tool_calls:
#             fn_name = call["function"]["name"]
#             args = call["function"].get("arguments", {})
#
#             result = None
#             if fn_name == "find_books":
#                 result = find_books(**args)
#             elif fn_name == "create_order":
#                 result = create_order(**args)
#             elif fn_name == "restock_book":
#                 result = restock_book(**args)
#             elif fn_name == "update_price":
#                 result = update_price(**args)
#             elif fn_name == "order_status":
#                 result = order_status(**args)
#             elif fn_name == "inventory_summary":
#                 result = inventory_summary(**args) if args else inventory_summary()
#
#             results.append({"tool": fn_name, "result": result})
#
#         return json.dumps(results, indent=5)
#
#     reply = resp.get("message", {}).get("content", "")
#     return reply