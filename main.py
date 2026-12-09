import os
import sys

_TRANS = bytes.maketrans(b".SE#\n", b"11100")


def _solve_scalar(data: bytes, pos: int, end: int, w: int, s_off: int, e_off: int, grid: bytearray, pad: bytes) -> int:
    rw = end - pos
    grid[122 : 122 + rw] = data[pos:end]
    grid[122 + rw : 122 + rw + w] = pad[:w]

    s = 122 + s_off
    e = 122 + e_off
    grid[s] = 100
    grid[e] = 200

    f1 = [s]
    f2 = [e]
    m1 = 100
    m2 = 200
    dist = 0
    while f1 and f2:
        if len(f1) > len(f2):
            f1, f2 = f2, f1
            m1, m2 = m2, m1
        if len(f1) == 1:
            u = f1[0]
            while True:
                dist += 1
                v1 = u + 1
                v2 = u - 1
                v3 = u + w
                v4 = u - w
                g1 = grid[v1]
                g2 = grid[v2]
                g3 = grid[v3]
                g4 = grid[v4]
                if g1 == m2 or g2 == m2 or g3 == m2 or g4 == m2:
                    return dist
                nxt_u = 0
                multi = None
                if g1 == 46:
                    grid[v1] = m1
                    nxt_u = v1
                if g2 == 46:
                    grid[v2] = m1
                    if nxt_u:
                        multi = [nxt_u, v2]
                    else:
                        nxt_u = v2
                if g3 == 46:
                    grid[v3] = m1
                    if multi is not None:
                        multi.append(v3)
                    elif nxt_u:
                        multi = [nxt_u, v3]
                    else:
                        nxt_u = v3
                if g4 == 46:
                    grid[v4] = m1
                    if multi is not None:
                        multi.append(v4)
                    elif nxt_u:
                        multi = [nxt_u, v4]
                    else:
                        nxt_u = v4
                if multi is not None:
                    f1 = multi
                    break
                if not nxt_u:
                    return -1
                d = nxt_u - u
                u = nxt_u
                p = w if (d == 1 or d == -1) else 1
                u0 = u
                while grid[u + d] == 46 and grid[u + p] <= 35 and grid[u - p] <= 35:
                    u += d
                if u != u0:
                    grid[u] = m1
                    grid[u - d] = m1
                    dist += (u - u0) // d
            continue
        dist += 1
        nxt = []
        nxt_append = nxt.append
        for u in f1:
            v = u + 1
            gv = grid[v]
            if gv == 46:
                grid[v] = m1
                nxt_append(v)
            elif gv == m2:
                return dist
            v = u - 1
            gv = grid[v]
            if gv == 46:
                grid[v] = m1
                nxt_append(v)
            elif gv == m2:
                return dist
            v = u + w
            gv = grid[v]
            if gv == 46:
                grid[v] = m1
                nxt_append(v)
            elif gv == m2:
                return dist
            v = u - w
            gv = grid[v]
            if gv == 46:
                grid[v] = m1
                nxt_append(v)
            elif gv == m2:
                return dist
        f1 = nxt
    return -1


def solve_batch(data: bytes) -> bytes:
    if b"\r" in data:
        data = data.replace(b"\r", b"")
    if not data.endswith(b"\n"):
        data += b"\n"

    nl = data.find(10)
    t = int(data[:nl])
    pos = nl + 1

    trans = _TRANS
    grid = bytearray(122 * 122)
    pad = bytes(122)
    out = []

    for _ in range(t):
        nl = data.find(10, pos)
        sp = data.find(32, pos, nl)
        r = int(data[pos:sp])
        c = int(data[sp + 1 : nl])
        pos = nl + 1

        w = c + 1
        rw = r * w
        end = pos + rw
        s_off = data.find(83, pos, end) - pos
        e_off = data.find(69, pos, end) - pos

        open_mask = int(data[pos:end].translate(trans), 2)

        f1 = 1 << (rw - 1 - s_off)
        f2 = 1 << (rw - 1 - e_off)
        unvisited = open_mask ^ f1 ^ f2

        dist = 0
        ans = -1
        for _ in range(16):
            nxt = (f1 << 1) | (f1 >> 1) | (f1 << w) | (f1 >> w)
            if nxt & f2:
                ans = dist + 1
                break
            f1 = nxt & unvisited
            if not f1:
                break
            unvisited ^= f1

            nxt = (f2 << 1) | (f2 >> 1) | (f2 << w) | (f2 >> w)
            if nxt & f1:
                ans = dist + 2
                break
            f2 = nxt & unvisited
            if not f2:
                break
            unvisited ^= f2
            dist += 2
        else:
            if f1.bit_count() <= 2 and f2.bit_count() <= 2:
                ans = _solve_scalar(data, pos, end, w, s_off, e_off, grid, pad)
            else:
                if f1.bit_length() <= f2.bit_length():
                    f, target = f1, f2
                else:
                    f, target = f2, f1
                target_lo = (target & -target).bit_length() - w
                while f and f.bit_length() < target_lo:
                    dist += 1
                    f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & unvisited
                    unvisited ^= f
                while f:
                    dist += 1
                    nxt = (f << 1) | (f >> 1) | (f << w) | (f >> w)
                    if nxt & target:
                        ans = dist
                        break
                    f = nxt & unvisited
                    unvisited ^= f

        pos = end
        out.append(str(ans))

    return ("\n".join(out) + "\n").encode("ascii")


def main() -> None:
    if os.path.isdir("/input"):
        names = os.listdir("/input")
        in_name = names[0]
        stem = in_name[:-3] if in_name.endswith(".in") else os.path.splitext(in_name)[0]
        with open("/input/" + in_name, "rb") as f:
            data = f.read()
        res = solve_batch(data)
        with open("/output/" + stem + ".out", "wb") as f:
            f.write(res)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve_batch(data))


if __name__ == "__main__":
    main()
