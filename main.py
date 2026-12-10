# SPDX-License-Identifier: MIT
"""Shortest Path Blitz — fastest exact solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
One Dijkstra (binary heap, exact ints) per distinct query source, with
early stop once every target of that source is settled, duplicate (s, t)
pairs cached, and distances reset only over nodes actually touched.
Standard library only, no network, no stdin/stdout.
"""
import heapq
import os

INF = 1 << 62  # > any possible path: (N-1) * 10**12 < 2.5e16


def main():
    names = os.listdir("/input")
    name = names[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # Queries start at index 3 + 3*m.
    qbase = 3 + 3 * m
    ans = [0] * q

    if m == 0:
        # No edges: only s == t is reachable, distance 0.
        for i in range(q):
            s = nums[qbase + 2 * i]
            t = nums[qbase + 2 * i + 1]
            ans[i] = 0 if s == t else -1
    else:
        adj = [[] for _ in range(n)]
        for i in range(m):
            u = nums[3 + 3 * i]
            v = nums[4 + 3 * i]
            w = nums[5 + 3 * i]
            adj[u].append((v, w))

        # Group queries by source; dedupe targets per source.
        by_src = {}
        for i in range(q):
            s = nums[qbase + 2 * i]
            t = nums[qbase + 2 * i + 1]
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(i, t)]
            else:
                lst.append((i, t))

        heappush = heapq.heappush
        heappop = heapq.heappop
        dist = [INF] * n
        mark = [0] * n  # target stamp per source (avoids a set lookup per pop)
        gen = 0
        touched = []

        for s, qlist in by_src.items():
            # Distinct targets for this source.
            targets = {}
            for i, t in qlist:
                prev = targets.get(t)
                if prev is None:
                    targets[t] = [i]
                else:
                    prev.append(i)
            gen += 1
            for t in targets:
                mark[t] = gen
            remaining = len(targets)

            dist[s] = 0
            touched.append(s)
            heap = [(0, s)]
            while heap and remaining:
                d, u = heappop(heap)
                if d != dist[u]:
                    continue
                if mark[u] == gen:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        heappush(heap, (nd, v))
            for t, idxs in targets.items():
                a = dist[t]
                a = a if a != INF else -1
                for i in idxs:
                    ans[i] = a
            for u in touched:
                dist[u] = INF
            touched.clear()

    out = "\n".join(map(str, ans)) + "\n"
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
