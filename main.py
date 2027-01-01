from fastapi import FastAPI
from pydantic import BaseModel
import ollama
import sqlite3

app = FastAPI(
    title="JARVIS AI",
    description="Personal AI Assistant",
    version="2.0"
)

MODEL = "qwen2.5:7b"
DB_NAME = "jarvis_memory.db"

SYSTEM_PROMPT = """
You are JARVIS, a highly capable personal AI assistant.

Your responsibilities:
- Answer questions accurately.
- Remember relevant details from previous conversations.
- Be intelligent, concise and practical.
- Never pretend to perform actions you haven't performed.
- Ask for confirmation before sensitive actions.

You currently have access only to conversation.
Do not claim to control external applications or devices.
"""


# Database setup
def init_database():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


init_database()


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


# Main page
@app.get("/")
def home():
    return {
        "status": "online",
        "assistant": "JARVIS",
        "model": MODEL,
        "memory": "enabled"
    }


# Chat endpoint
@app.post("/chat")
def chat(request: ChatRequest):

    conn = sqlite3.connect(DB_NAME)

    # Retrieve previous conversation
    cursor = conn.execute("""
        SELECT role, content
        FROM conversations
        WHERE session_id = ?
        ORDER BY id DESC
        LIMIT 20
    """, (request.session_id,))

    history = cursor.fetchall()
    history.reverse()

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    for role, content in history:
        messages.append({
            "role": role,
            "content": content
        })

    messages.append({
        "role": "user",
        "content": request.message
    })

    # Ask the AI model
    response = ollama.chat(
        model=MODEL,
        messages=messages
    )

    reply = response["message"]["content"]

    # Save conversation
    conn.execute("""
        INSERT INTO conversations (session_id, role, content)
        VALUES (?, ?, ?)
    """, (request.session_id, "user", request.message))

    conn.execute("""
        INSERT INTO conversations (session_id, role, content)
        VALUES (?, ?, ?)
    """, (request.session_id, "assistant", reply))

    conn.commit()
    conn.close()

    return {
        "assistant": "JARVIS",
        "reply": reply,
        "memory": "saved"
    }


# Retrieve conversation history
@app.get("/history/{session_id}")
def get_history(session_id: str):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.execute("""
        SELECT role, content, timestamp
        FROM conversations
        WHERE session_id = ?
        ORDER BY id ASC
    """, (session_id,))

    records = cursor.fetchall()
    conn.close()

    return {
        "session_id": session_id,
        "history": [
            {
                "role": row[0],
                "content": row[1],
                "timestamp": row[2]
            }
            for row in records
        ]
    }