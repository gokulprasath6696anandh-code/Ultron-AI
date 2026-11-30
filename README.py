# Ultron-AI
this repo is a demo of my own  ai project
import json, os, sqlite3, threading, urllib.request, urllib.error, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP_DIR = Path.home() / ".ultron_local_ai"
APP_DIR.mkdir(exist_ok=True)
DB_PATH = APP_DIR / "memory.db"
MODEL = os.environ.get("ULTRON_MODEL", "qwen2.5:1.5b")
HOST, PORT = "127.0.0.1", 8765
SYSTEM = (
    "You are ULTRON, a personal AI assistant running locally on the user's Mac. "
    "Be calm, intelligent, practical, and concise. Explain technical steps for a beginner. "
    "Be honest: never claim to have performed computer actions unless a tool actually did so. "
    "This starter cannot control the computer. Never request passwords or private keys. "
    "Ask for human confirmation before sensitive or destructive actions."
)

def connect_db():
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, role TEXT, content TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
    con.execute("CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY, content TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
    con.commit()
    return con

def memories():
    with connect_db() as con:
        return [r[0] for r in con.execute("SELECT content FROM memories ORDER BY id DESC LIMIT 30")]

def save_memory(content):
    with connect_db() as con:
        con.execute("INSERT INTO memories(content) VALUES(?)", (content.strip()[:1000],))
        con.commit()

def history():
    with connect_db() as con:
        rows = con.execute("SELECT role, content FROM messages ORDER BY id DESC LIMIT 16").fetchall()
    return [{"role": r, "content": c} for r, c in reversed(rows)]

def save_message(role, content):
    with connect_db() as con:
        con.execute("INSERT INTO messages(role, content) VALUES(?, ?)", (role, content))
        con.commit()

def clear_history():
    with connect_db() as con:
        con.execute("DELETE FROM messages")
        con.commit()
