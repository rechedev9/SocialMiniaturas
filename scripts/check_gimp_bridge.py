#!/usr/bin/env python3
"""Verify that GIMP 3's gimp-mcp plugin socket is reachable on localhost."""

import argparse
import json
import socket
import sys
import time


def check(host: str, port: int, retries: int, delay: float) -> int:
    for attempt in range(1, retries + 1):
        try:
            with socket.create_connection((host, port), timeout=1.5) as sock:
                sock.settimeout(3.0)
                sock.sendall(json.dumps({"type": "check_server", "params": {}}).encode("utf-8"))
                reply = sock.recv(4096).decode("utf-8", errors="replace").strip()
                data = json.loads(reply)
                if data.get("status") == "success" and data.get("results", {}).get("running") is True:
                    print(f"OK (attempt {attempt}): {reply}")
                    return 0
                print(f"UNEXPECTED REPLY (attempt {attempt}): {reply}")
        except OSError as exc:
            if attempt == retries:
                print(f"FAILED after {retries} attempts on {host}:{port}: {exc}", file=sys.stderr)
                return 1
            time.sleep(delay)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Check GIMP 3 MCP bridge status.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9877)
    parser.add_argument("--retries", type=int, default=15)
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()
    return check(args.host, args.port, args.retries, args.delay)


if __name__ == "__main__":
    raise SystemExit(main())
