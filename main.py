"""Fastest multi-source shortest paths over up to 32 directed road networks.

Reads the single ``.in`` file from MAKEFUN_INPUT_DIR (fallback ``/input``)
and writes ``<name>.out`` into MAKEFUN_OUTPUT_DIR (fallback ``/output``),
one ``reachable_count distance_sum`` line per map, in input order.

Speed notes (all measured, see README): the whole input is parsed in one
``map(int, data.split())`` pass; edges are built from strided slices so the
triple loop runs in C-level zip iteration; small maps use tuple adjacency
while maps with at least 10000 roads use two parallel lists (cheaper when
tens of thousands of edge tuples would otherwise be allocated); the cyclic
garbage collector is disabled because this program creates no reference
cycles, and the C accelerator ``_heapq`` avoids compiling ``heapq.py`` on
every run.  Reachable count and distance sum are accumulated when a node
is finalized (its first, smallest heap pop), never by rescanning.
"""

from gc import disable as _gc_disable

try:
    from _heapq import heappop, heappush
except ImportError:  # pragma: no cover - CPython always ships _heapq
    from heapq import heappop, heappush

from os import environ, listdir, makedirs
from os.path import join

_gc_disable()

_PARALLEL_MIN_ROADS = 10000
_INF = 1 << 62


def solve():
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    name = None
    for entry in listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return

    with open(join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    if not nums:
        return

    pos = 1
    lines = []
    append_line = lines.append
    push = heappush
    pop = heappop
    inf = _INF

    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        end = pos + 3 * m
        us = nums[pos:end:3]
        vs = nums[pos + 1:end:3]
        ws = nums[pos + 2:end:3]
        pos = end

        dist = [inf] * n
        heap = []
        for hub in hubs:
            if dist[hub]:
                dist[hub] = 0
                push(heap, (0, hub))

        reachable = 0
        distance_sum = 0

        if m >= _PARALLEL_MIN_ROADS:
            adj_v = [[] for _ in range(n)]
            adj_w = [[] for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                adj_v[u].append(v)
                adj_w[u].append(w)
            del us, vs, ws
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                reachable += 1
                distance_sum += d
                for v, w in zip(adj_v[u], adj_w[u]):
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd, v))
        else:
            adj = [[] for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                adj[u].append((v, w))
            del us, vs, ws
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                reachable += 1
                distance_sum += d
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd, v))

        append_line(f"{reachable} {distance_sum}")

    makedirs(out_dir, exist_ok=True)
    with open(join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(lines))
        if lines:
            fh.write("\n")


if __name__ == "__main__":
    solve()
