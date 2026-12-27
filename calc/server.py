#!/usr/bin/env python3
"""Калькулятор на Unix domain socket. Строка запроса -> строка ответа."""
import os
import socketserver
import stat
import sys

from calc import MAX_LEN, calc

PATH = sys.argv[1] if len(sys.argv) > 1 else "/tmp/calc.sock"


class Handler(socketserver.StreamRequestHandler):
    timeout = 30

    def handle(self):
        try:
            while line := self.rfile.readline(1024):
                if not line.endswith(b"\n"):
                    break        # оборванный или слишком длинный запрос
                try:
                    reply = str(calc(line.decode().strip()))
                except (ValueError, UnicodeDecodeError) as exc:
                    reply = f"error: {exc}"
                self.wfile.write(reply.encode() + b"\n")
        except (TimeoutError, ConnectionError):
            pass


def main():
    if os.path.exists(PATH):
        if not stat.S_ISSOCK(os.stat(PATH).st_mode):
            sys.exit(f"{PATH} существует и это не сокет")
        os.unlink(PATH)          # остался от прошлого запуска
    old = os.umask(0o177)        # сокет сразу создаётся с правами 0600
    server = socketserver.ThreadingUnixStreamServer(PATH, Handler)
    os.umask(old)
    server.daemon_threads = True
    print(f"Сервер: {PATH}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        os.unlink(PATH)


if __name__ == "__main__":
    main()
