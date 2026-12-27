#!/usr/bin/env python3
"""Упрощённая Kademlia: модель сети в одном процессе (без UDP)."""
import hashlib
import random

BITS = 160
K = 4        # размер k-bucket и число копий значения
ALPHA = 3    # сколько узлов опрашивается за раунд


def make_id(text):
    return int.from_bytes(hashlib.sha1(text.encode()).digest(), "big")


class Node:
    def __init__(self, name):
        self.name, self.id = name, make_id(name)
        self.buckets = [[] for _ in range(BITS)]
        self.store = {}
        self.alive = True

    def remember(self, other):
        if other is self:
            return
        # номер ведра = номер старшего различающегося бита
        bucket = self.buckets[(self.id ^ other.id).bit_length() - 1]
        if other in bucket:
            return
        bucket[:] = [n for n in bucket if n.alive]
        if len(bucket) < K:          # долгоживущие узлы не вытесняются
            bucket.append(other)

    def closest(self, target, count=K):
        known = [n for bucket in self.buckets for n in bucket]
        return sorted(known, key=lambda n: n.id ^ target)[:count]


def lookup(start, target):
    """Итеративный поиск K ближайших живых узлов. Возвращает (узлы, раунды)."""
    found = {start.id: start}
    found.update((n.id, n) for n in start.closest(target))
    asked, rounds = {start.id}, 0
    while True:
        best = sorted((n for n in found.values() if n.alive), key=lambda n: n.id ^ target)[:K]
        todo = [n for n in best if n.id not in asked][:ALPHA]
        if not todo:
            return best, rounds
        rounds += 1
        for node in todo:
            asked.add(node.id)
            node.remember(start)
            for other in node.closest(target):
                if other.alive:
                    found[other.id] = other
                    start.remember(other)


def join(node, bootstrap):
    node.remember(bootstrap)
    lookup(node, node.id)


def put(start, key, value):
    nodes, _ = lookup(start, make_id(key))
    for node in nodes:
        node.store[key] = value
    return nodes


def get(start, key):
    nodes, rounds = lookup(start, make_id(key))
    for node in [start, *nodes]:
        if key in node.store:
            return node.store[key], rounds
    return None, rounds


def build(size):
    nodes = [Node(f"node-{i}") for i in range(size)]
    for node in nodes[1:]:
        join(node, nodes[0])
    return nodes


def main():
    random.seed(1)
    nodes = build(100)
    holders = put(nodes[5], "lecture.pdf", "192.0.2.10:6881")
    print("Ключ lecture.pdf, ID", f"{make_id('lecture.pdf'):040x}"[:12] + "...")
    print("Значение хранят:", ", ".join(n.name for n in holders))
    value, rounds = get(nodes[77], "lecture.pdf")
    print(f"get с node-77: {value} (раундов: {rounds})")

    for node in holders[:K - 1]:
        node.alive = False
    print(f"Отключены {K - 1} из {K} хранителей")
    value, rounds = get(nodes[42], "lecture.pdf")
    print(f"get с node-42: {value} (раундов: {rounds})")

    print("\nТаблица маршрутизации node-0 (непустые k-buckets):")
    for index, bucket in enumerate(nodes[0].buckets):
        if bucket:
            print(f"  бит {index}: {', '.join(n.name for n in bucket)}")

    print("\nУзлов | средних раундов поиска (200 запросов)")
    for size in (10, 100, 1000):
        net = build(size)
        total = sum(lookup(random.choice(net), make_id(f"key-{i}"))[1] for i in range(200))
        print(f"{size:5} | {total / 200:.2f}")


if __name__ == "__main__":
    main()
