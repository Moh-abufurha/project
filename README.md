Library Desk Agent

A native AI agent for library management using the Ollama Llama 3 model and a SQLite database.
It allows the user to have a conversation with the AI, which can execute commands such as:
- Find books
- Create orders
- Restock books
- Update prices
- View order status
- View low-stock books

---

Key Components

| Folder/File | Description |
|----------------|---------|
| `agent.py` | Smart agent logic and integration with LLM + Library Tools |
| `tools.py` | Contains tools (find_books, create_order, …) connected to the database |
| `libraryDB.py` | Create and populate the database |
| `library.db` | SQLite database ready |
| `user_interface.py` | Flask API for connecting the AI ​​to the browser |
| `app/index.html` | Conversational Interface (Frontend UI) |

| `env.example.txt` | Example environment values ​​(model URL and model name) |

| `docs/DEMO.md` | Video guide and screenshots (for documentation) |

---

Requirements

- Python 3.10 or later
- Flask and requests library
- Run the Ollama model locally (e.g., `ollama run llama3`)
- Windows or Linux operating system
-python libraryDB.py   
-python user_interface.py 
