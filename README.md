# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/airdropmenn-max/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/airdropmenn-max/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty
[32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5):
given up to 32 directed weighted road networks (each up to 5000 nodes,
25000 roads, 10 dispatch hubs), print for every map the number of nodes
reachable from the nearest hub and the sum of those shortest distances.
Lowest CPU time wins; every hidden test must finish within 0.75 s.

## How it runs

`main.py` (Python 3.13, standard library only) is run as
`python3 -P -s main.py` from any working directory. It reads the single
`.in` file from `MAKEFUN_INPUT_DIR` (fallback `/input`) and writes the
matching `.out` file into `MAKEFUN_OUTPUT_DIR` (fallback `/output`), one
`reachable_count distance_sum` line per map, in input order. It never
deletes or clears the output directory.

## Algorithm

Multi-source Dijkstra per map: all hubs start in the heap at distance 0,
and the reachable count and distance sum are accumulated when a node is
finalized (its first, smallest heap pop), so there is no final rescan.
Duplicate hubs, zero-weight roads, parallel roads, self-loops and
unreachable nodes are all handled.

Speed choices, each picked by A/B benchmark rather than assumed:

- The whole input is parsed in one `list(map(int, data.split()))` pass
  (beat str-split and comprehension parsing; an `eval`-based parse was
  catastrophically slow and rejected).
- Edges are built from strided slices (`nums[pos:end:3]` etc.) so the
  per-edge loop iterates a C-level `zip`.
- Maps with fewer than 10000 roads use tuple adjacency `(v, w)`; maps
  with at least 10000 roads use two parallel lists, which measured
  faster once tens of thousands of edge tuples would be allocated
  (e.g. 3 maps of 500 nodes / 25000 roads: ~55 ms vs ~60 ms CPU).
  Encoded-integer adjacency, encoded heap entries, append-method caches
  and an O(N^2) dense-matrix Dijkstra were all benchmarked and lost.
- The cyclic garbage collector is disabled: the program builds no
  reference cycles, and this alone saved up to ~20% CPU on sparse
  many-map inputs (32 maps of 5000 nodes / 2500 roads: ~56 ms vs
  ~72 ms median CPU).
- `heappop`/`heappush` come from the C accelerator `_heapq`, avoiding
  recompiling `heapq.py` on every run in the read-only sandbox.

## Local measurements

Synthetic inputs shaped like the hidden tests (80,000 roads total unless
noted), final `main.py` as a subprocess including interpreter startup,
wall time on the build machine:

| Scenario | Roads | Wall min | Wall median |
| --- | ---: | ---: | ---: |
| 32 maps, 900 nodes / 2500 roads | 80,000 | 106 ms | 110 ms |
| 2 maps 5000/25000 + 10 maps 1000/3000 | 80,000 | 143 ms | 185 ms |
| 1 map, 5000 nodes / 25000 roads | 25,000 | 49 ms | 82 ms |
| 32 dense maps, 120 nodes / 2500 roads | 80,000 | 113 ms | 142 ms |
| 32 sparse maps, 5000 nodes / 2500 roads | 80,000 | 90 ms | 133 ms |

All comfortably below the 750 ms per-test cap. The kit's three dev cases
(`ex1-brief`, `ex2-edges`, `p1-practice`) match their reference outputs
exactly.

## License

MIT, see `LICENSE`.
