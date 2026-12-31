#!/usr/bin/env python3
"""
Agent Tool: sql_query
Execute a parameterized SQL query.

Usage:
  python tools/sql_query.py 'SELECT * FROM users WHERE email = %s' '["test@example.com"]'
"""

import sys
import json
import os
import psycopg2
from psycopg2.extras import RealDictCursor

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Missing SQL"}))
        sys.exit(1)

    sql = sys.argv[1]
    params = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []

    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "testdb"),
        user=os.getenv("DB_USER", "testuser"),
        password=os.getenv("DB_PASSWORD", "testpass"),
    )

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            if cur.description:
                rows = cur.fetchall()
                # Convert to serializable
                result = [dict(row) for row in rows]
            else:
                result = {"rowcount": cur.rowcount}
            print(json.dumps(result, default=str))
    finally:
        conn.close()

if __name__ == "__main__":
    main()
