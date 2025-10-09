from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os, sys
from agent import chat

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.join(BASE_DIR, "app")

sys.path.append("D:\library_agent\agent.py")



app = Flask(__name__, static_folder=APP_DIR)
CORS(app)

@app.route("/")
def home():
    return send_from_directory(APP_DIR, "index.html")

@app.route("/chat", methods=["POST"])
def chat_api():
    data = request.get_json()
    user_message = data.get("message", "")
    if not user_message:
        return jsonify({"reply": "Please enter a message."})
    try:
        bot_reply = chat(user_message)
        return jsonify({"reply": bot_reply})
    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
