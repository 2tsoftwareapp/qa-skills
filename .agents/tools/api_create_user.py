#!/usr/bin/env python3
"""
Agent Tool: api_create_user
Create a user via API.

Usage:
  python .agents/tools/api_create_user.py '{"email":"test@example.com","password":"Pass123!"}'
"""

import sys
import json
import os
import requests

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Missing input JSON"}))
        sys.exit(1)

    data = json.loads(sys.argv[1])
    base_url = os.getenv("API_BASE_URL", "http://localhost:3000/api")

    resp = requests.post(f"{base_url}/users", json=data)
    print(json.dumps(resp.json() if resp.ok else {"error": resp.text, "status": resp.status_code}))

if __name__ == "__main__":
    main()
