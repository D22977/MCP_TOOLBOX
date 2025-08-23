#!/usr/bin/env python3
"""
calendar_mcp_server.py

An MCP server for calendar-related functions.
"""

import sys
import json
import calendar

def get_days_in_month(year, month):
    """Calculates the number of days in a given month and year."""
    if not 1 <= month <= 12:
        return {"error": "Month must be between 1 and 12"}
    try:
        _, num_days = calendar.monthrange(year, month)
        return {"days": num_days}
    except TypeError:
        return {"error": "Year and month must be integers"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}

def handle_request(request):
    """Handles a single JSON-RPC request."""
    try:
        req = json.loads(request)
        method = req.get("method")
        params = req.get("params", {})
        request_id = req.get("id")

        result = None
        error = None

        if method == "get_days_in_month":
            res = get_days_in_month(params.get("year"), params.get("month"))
            if "error" in res:
                error = {"code": -32602, "message": res["error"]}
            else:
                result = res
        else:
            error = {"code": -32601, "message": "Method not found"}

        response = {"jsonrpc": "2.0", "id": request_id}
        if error:
            response["error"] = error
        else:
            response["result"] = result

        return json.dumps(response)

    except json.JSONDecodeError:
        return json.dumps({
            "jsonrpc": "2.0",
            "error": {"code": -32700, "message": "Parse error"},
            "id": None
        })
    except Exception as e:
        return json.dumps({
            "jsonrpc": "2.0",
            "error": {"code": -32603, "message": f"Internal error: {e}"},
            "id": None
        })

def main():
    """Main loop to read requests from stdin and write responses to stdout."""
    for line in sys.stdin:
        response = handle_request(line.strip())
        print(response)
        sys.stdout.flush()

if __name__ == "__main__":
    main()
