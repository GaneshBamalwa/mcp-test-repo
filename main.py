import os
import sqlite3
from fastmcp.server import FastMCP

# Database path
db_path = os.path.join(os.path.dirname(__file__), "expense_db.db")

# MCP server
mcp = FastMCP(name="Demo-Server")


def init_db():
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)
        conn.commit()


init_db()


# ---------------- MCP TOOLS ---------------- #

@mcp.tool()
def add_expense(
    date: str,
    amount: float,
    category: str,
    subcategory: str = "",
    note: str = ""
) -> str:
    """
    Add a new expense.
    Date format: YYYY-MM-DD
    """
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO expenses (date, amount, category, subcategory, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (date, amount, category, subcategory, note)
        )
        conn.commit()

    return "Expense added successfully."


@mcp.tool()
def list_expenses():
    """
    List all expenses.
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM expenses ORDER BY date").fetchall()

    return [dict(row) for row in rows]


@mcp.tool()
def summarize_expenses(start_date: str, end_date: str):
    """
    Summarize expenses between two dates (inclusive).
    Date format: YYYY-MM-DD
    """
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT category, SUM(amount) as total
            FROM expenses
            WHERE date BETWEEN ? AND ?
            GROUP BY category
            """,
            (start_date, end_date)
        ).fetchall()

    summary = {category: total for category, total in rows}

    return {
        "start_date": start_date,
        "end_date": end_date,
        "summary": summary
    }



if __name__ == "__main__":
    mcp.run(transport="http", host = "0.0.0.0", port = 8000)