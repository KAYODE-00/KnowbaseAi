import sqlite3
import json
import uuid

from datetime import datetime, timezone
from backend.config import settings

DB_PATH = settings.STORAGE_DIR / "knowledgebase.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                document_filename TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                chat_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources TEXT DEFAULT '[]',
                created_at TEXT NOT NULL,
                FOREIGN KEY(chat_id) REFERENCES chats(id)
                    ON DELETE CASCADE
            );
        """)


def create_chat(document_filename: str, title: str = "New chat"):
    chat_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO chats
            (id, title, document_filename, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (chat_id, title, document_filename, now, now)
        )

    return get_chat(chat_id)


def get_chat(chat_id: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM chats WHERE id = ?",
            (chat_id,)
        ).fetchone()

    return dict(row) if row else None


def list_chats():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM chats ORDER BY updated_at DESC"
        ).fetchall()

    return [dict(row) for row in rows]


def rename_chat(chat_id: str, title: str):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            UPDATE chats
            SET title = ?, updated_at = ?
            WHERE id = ?
            """,
            (title, now, chat_id)
        )

    return get_chat(chat_id)


def delete_chat(chat_id: str):
    with get_connection() as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )

        connection.execute(
            "DELETE FROM chats WHERE id = ?",
            (chat_id,)
        )


def save_message(chat_id: str, role: str, content: str, sources=None):
    message_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO messages
            (id, chat_id, role, content, sources, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                message_id,
                chat_id,
                role,
                content,
                json.dumps(sources or []),
                now
            )
        )

        connection.execute(
            "UPDATE chats SET updated_at = ? WHERE id = ?",
            (now, chat_id)
        )


def get_chat_messages(chat_id: str):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM messages
            WHERE chat_id = ?
            ORDER BY created_at ASC
            """,
            (chat_id,)
        ).fetchall()

    messages = []

    for row in rows:
        message = dict(row)
        message["sources"] = json.loads(message["sources"])
        messages.append(message)

    return messages