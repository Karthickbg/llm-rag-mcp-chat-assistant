
import sqlite3

DATABASE_NAME = "knowledge.db"

orders = [
    (
        "demo-tenant",
        "12345",
        "John Doe",
        "Wireless Headphones",
        "2023-09-15",
        "Shipped"
    ),
    (
        "demo-tenant",
        "67890",
        "Jane Smith",
        "Smartwatch",
        "2023-09-20",
        "Processing"
    )
]


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS knowledge_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id TEXT NOT NULL,
            external_id TEXT NOT NULL,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT,
            tags TEXT NOT NULL,
            language TEXT NOT NULL,
            updated_at TEXT NOT NULL,

            UNIQUE (tenant_id, external_id)
        )
    """)

    connection.execute(""" 
        CREATE TABLE IF NOT EXISTS knowledge_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id TEXT NOT NULL,
            external_id TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            title TEXT NOT NULL,
            type TEXT NOT NULL,
            chunk_text TEXT NOT NULL,
            category TEXT,
            language TEXT NOT NULL,

            UNIQUE (tenant_id, external_id, chunk_index)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS conversation_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id TEXT NOT NULL,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_conversation_messages
        ON conversation_messages (
            tenant_id,
            conversation_id,
            id
        );
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            tenant_id TEXT NOT NULL,
            order_number TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            product TEXT NOT NULL,
            purchase_date TEXT NOT NULL,
            status TEXT NOT NULL,

            PRIMARY KEY (tenant_id, order_number)
        )
    """)

    connection.executemany("""
        INSERT OR IGNORE INTO orders (
            tenant_id,
            order_number,
            customer_name,
            product,
            purchase_date,
            status
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, orders)

    connection.commit()
    connection.close()
