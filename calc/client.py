#!/usr/bin/env python3
"""client.py [путь_к_сокету] выражение..."""
import socket
import sys

args = sys.argv[1:]
path = args.pop(0) if args and args[0].startswith("/") else "/tmp/calc.sock"
if not args:
    sys.exit(__doc__)
with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
    sock.settimeout(5)
    try:
        sock.connect(path)
    except OSError as exc:
        sys.exit(f"нет соединения с {path}: {exc}")
    replies = sock.makefile("r", encoding="utf-8")
    for expression in args:
        sock.sendall(expression.encode() + b"\n")
        print(f"{expression} = {replies.readline().strip()}")
