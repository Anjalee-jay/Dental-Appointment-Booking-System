from __future__ import annotations

from threading import Lock
from uuid import uuid4

from flask import Flask, jsonify, render_template, request, session

from dental_agent.chat import run_turn


app = Flask(__name__)
app.secret_key = "replace-this-in-production"

_HISTORIES: dict[str, list] = {}
_LOCK = Lock()


def _get_history_key() -> str:
    key = session.get("chat_id")
    if not key:
        key = str(uuid4())
        session["chat_id"] = key
    return key


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Message is required."}), 400

    chat_id = _get_history_key()
    with _LOCK:
        history = _HISTORIES.get(chat_id, [])

    try:
        answer, updated_history = run_turn(history, message)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    with _LOCK:
        _HISTORIES[chat_id] = updated_history

    return jsonify({"answer": answer or "I could not generate a response."})


@app.post("/api/reset")
def reset():
    chat_id = _get_history_key()
    with _LOCK:
        _HISTORIES.pop(chat_id, None)
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8502, debug=False)