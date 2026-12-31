#!/usr/bin/env python3
"""
Agent Tool: api_delete_user
Delete a user via API.

Usage:
  python .agents/tools/api_delete_user.py '{"id":"u_123"}'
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

    resp = requests.delete(f"{base_url}/users/{data['id']}")
    result = {"success": resp.ok, "status": resp.status_code}
    if not resp.ok:
        result["error"] = resp.text
    print(json.dumps(result))

if __name__ == "__main__":
    main()
