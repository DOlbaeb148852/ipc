#!/bin/sh
# Запускает все части и сохраняет вывод в output.txt
set -eu
cd "$(dirname "$0")"
make -s
sock=$(mktemp -u)
python3 calc/server.py "$sock" >/dev/null & server=$!
trap 'kill -INT $server 2>/dev/null || true; kill $server 2>/dev/null || true' EXIT
sleep 0.5
{
    echo "=== DHT ==="; python3 dht/dht.py
    echo; echo "=== Калькулятор через Unix socket ==="
    echo "права сокета: $(stat -c %a "$sock")"
    python3 calc/client.py "$sock" "12+30*2" "(1+2)*3" "7/2" "1/0" "2+"
    echo; echo "=== Shared memory ==="; shm/shm
} > output.txt
cat output.txt
